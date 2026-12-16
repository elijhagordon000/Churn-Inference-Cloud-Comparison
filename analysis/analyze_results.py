from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import math
import numpy as np


def percentile(values, percent):
    sorted_values = sorted(values)
    index = math.ceil((percent / 100) * len(sorted_values)) - 1
    return sorted_values[index]


results_dir = Path("results")

files = list(results_dir.glob("*.csv"))

dataframes = []

for file in files:
    df = pd.read_csv(file)
    df["source_file"] = file.name
    dataframes.append(df)

all_results = pd.concat(dataframes, ignore_index=True)

print(all_results.head())
print(f"Loaded {len(files)} CSV files")



# Select official steady-state experiments

official_files = []

# ECS: use the original steady-state runs
for concurrency in [1, 5, 10, 20]:
    for run in [1, 2, 3]:
        official_files.append(
            f"ecs_steady_c{concurrency}_run{run}.csv"
        )

# Lambda c1 and c5: original runs are valid
for concurrency in [1, 5]:
    for run in [1, 2, 3]:
        official_files.append(
            f"lambda_steady_c{concurrency}_run{run}.csv"
        )

# Lambda c10 and c20: use the corrected quota-1000 runs
for concurrency in [10, 20]:
    for run in [1, 2, 3]:
        official_files.append(
            f"lambda_q1000_steady_c{concurrency}_run{run}.csv"
        )

steady_results = all_results[
    all_results["source_file"].isin(official_files)
].copy()

print("\nOfficial steady-state files:")
print(steady_results["source_file"].unique())

print(
    f"\nLoaded {steady_results['source_file'].nunique()} "
    "official steady-state files"
)



successful = df[df["status_code"] == 200]

average = successful["latency_ms"].mean()
p50 = successful["latency_ms"].quantile(0.50)
p95 = successful["latency_ms"].quantile(0.95)
p99 = successful["latency_ms"].quantile(0.99)

error_rate = (
    (len(df) - len(successful))
    / len(df)
) * 100



# Calculate statistics for each run


run_summaries = []

for source_file, df in steady_results.groupby("source_file"):

    successful = df[df["status_code"] == 200]

    run_summaries.append({
        "source_file": source_file,
        "system": df["system"].iloc[0],
        "concurrency": df["concurrency"].iloc[0],
        "average_latency": successful["latency_ms"].mean(),
        "p50": percentile(successful["latency_ms"], 50),
        "p95": percentile(successful["latency_ms"], 95),
        "p99": percentile(successful["latency_ms"], 99),
        "error_rate": (
            (len(df) - len(successful)) / len(df)
        ) * 100
    })

run_summary = pd.DataFrame(run_summaries)

print("\nIndividual run summaries:")
print(run_summary)

# Aggregate the 3 repititions
summary = (
    run_summary
    .groupby(["system", "concurrency"])
    .agg({
        "average_latency": "mean",
        "p50": "mean",
        "p95": "mean",
        "p99": "mean",
        "error_rate": "mean"
    })
    .reset_index()
)

Path("tables").mkdir(exist_ok=True)

run_summary.to_csv(
    "tables/individual_run_summary.csv",
    index=False
)

summary.to_csv(
    "tables/steady_state_summary.csv",
    index=False
)

print("\nSaved summary tables.")




print("\nAggregated results:")
print(summary)



for system in ["lambda", "ecs"]:
    subset = summary[summary["system"] == system]

    plt.plot(
        subset["concurrency"],
        subset["p50"],
        marker="o",
        label=system.upper()
    )

plt.xlabel("Concurrent Requests")
plt.ylabel("p50 Latency (ms)")
plt.title("Median Latency vs. Concurrency")
plt.legend()
plt.tight_layout()
plt.savefig("figures/latency_vs_concurrency.png", dpi=300)
plt.close()

# Generate p95 latency figure

plt.figure()

for system in ["lambda", "ecs"]:
    subset = summary[summary["system"] == system]

    plt.plot(
        subset["concurrency"],
        subset["p95"],
        marker="o",
        label=system.upper()
    )

plt.xlabel("Concurrent Requests")
plt.ylabel("p95 Latency (ms)")
plt.title("p95 Latency vs. Concurrency")
plt.xticks([1, 5, 10, 20])
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig(
    "figures/p95_latency_vs_concurrency.png",
    dpi=300
)

plt.close()

# Generate p99 latency figure

plt.figure()

for system in ["lambda", "ecs"]:
    subset = summary[summary["system"] == system]

    plt.plot(
        subset["concurrency"],
        subset["p99"],
        marker="o",
        label=system.upper()
    )

plt.xlabel("Concurrent Requests")
plt.ylabel("p99 Latency (ms)")
plt.title("p99 Latency vs. Concurrency")
plt.xticks([1, 5, 10, 20])
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig(
    "figures/p99_latency_vs_concurrency.png",
    dpi=300
)

plt.close()

# Throughput Data:
throughput_runs = pd.DataFrame([
    # ECS
    {"system": "ecs", "concurrency": 1,  "run": 1, "throughput": 8.83},
    {"system": "ecs", "concurrency": 1,  "run": 2, "throughput": 9.42},
    {"system": "ecs", "concurrency": 1,  "run": 3, "throughput": 9.37},

    {"system": "ecs", "concurrency": 5,  "run": 1, "throughput": 36.26},
    {"system": "ecs", "concurrency": 5,  "run": 2, "throughput": 33.59},
    {"system": "ecs", "concurrency": 5,  "run": 3, "throughput": 35.43},

    {"system": "ecs", "concurrency": 10, "run": 1, "throughput": 45.43},
    {"system": "ecs", "concurrency": 10, "run": 2, "throughput": 43.57},
    {"system": "ecs", "concurrency": 10, "run": 3, "throughput": 41.73},

    {"system": "ecs", "concurrency": 20, "run": 1, "throughput": 49.95},
    {"system": "ecs", "concurrency": 20, "run": 2, "throughput": 48.15},
    {"system": "ecs", "concurrency": 20, "run": 3, "throughput": 47.18},

    # Lambda
    {"system": "lambda", "concurrency": 1, "run": 1, "throughput": 5.04},
    {"system": "lambda", "concurrency": 1, "run": 2, "throughput": 4.89},
    {"system": "lambda", "concurrency": 1, "run": 3, "throughput": 4.84},

    {"system": "lambda", "concurrency": 5, "run": 1, "throughput": 23.58},
    {"system": "lambda", "concurrency": 5, "run": 2, "throughput": 23.78},
    {"system": "lambda", "concurrency": 5, "run": 3, "throughput": 23.49},

    # quota-1000 corrected c10
    {"system": "lambda", "concurrency": 10, "run": 1, "throughput": 34.10},
    {"system": "lambda", "concurrency": 10, "run": 2, "throughput": 35.79},
    {"system": "lambda", "concurrency": 10, "run": 3, "throughput": 35.70},

    # quota-1000 corrected c20
    {"system": "lambda", "concurrency": 20, "run": 1, "throughput": 43.41},
    {"system": "lambda", "concurrency": 20, "run": 2, "throughput": 42.46},
    {"system": "lambda", "concurrency": 20, "run": 3, "throughput": 43.15},
])

throughput_summary = (
    throughput_runs
    .groupby(["system", "concurrency"])["throughput"]
    .mean()
    .reset_index()
)

print("\nThroughput summary:")
print(throughput_summary)

throughput_runs.to_csv(
    "tables/throughput_run_summary.csv",
    index=False
)

throughput_summary.to_csv(
    "tables/throughput_summary.csv",
    index=False
)



# Generate throughpoint 

plt.figure()

for system in ["lambda", "ecs"]:
    subset = throughput_summary[
        throughput_summary["system"] == system
    ]

    plt.plot(
        subset["concurrency"],
        subset["throughput"],
        marker="o",
        label=system.upper()
    )

plt.xlabel("Concurrent Requests")
plt.ylabel("Successful Throughput (requests/second)")
plt.title("Throughput vs. Concurrency")
plt.xticks([1, 5, 10, 20])
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig(
    "figures/throughput_vs_concurrency.png",
    dpi=300
)

plt.close()

# Cold vs warm Lambda latency:
cold_warm_runs = pd.DataFrame([
    {
        "run": 1,
        "cold_latency": 3800.59,
        "warm_latency": 223.06,
        "init_duration": 3160.23
    },
    {
        "run": 2,
        "cold_latency": 3797.48,
        "warm_latency": 213.95,
        "init_duration": 3327.32
    },
    {
        "run": 3,
        "cold_latency": 3604.11,
        "warm_latency": 207.29,
        "init_duration": 3144.91
    }
])

cold_mean = cold_warm_runs["cold_latency"].mean()
warm_mean = cold_warm_runs["warm_latency"].mean()
init_mean = cold_warm_runs["init_duration"].mean()

print("\nCold-start summary:")
print(f"Mean cold latency: {cold_mean:.2f} ms")
print(f"Mean warm latency: {warm_mean:.2f} ms")
print(f"Mean init duration: {init_mean:.2f} ms")
print(f"Mean cold-start penalty: {cold_mean - warm_mean:.2f} ms")
print(f"Mean cold-start penalty: "f"{cold_mean - warm_mean:.2f} ms")

cold_warm_runs.to_csv(
    "tables/cold_warm_runs.csv",
    index=False
)

#  Generate cold vs warm figure

cold_warm_summary = pd.DataFrame([
    {"state": "Cold", "latency": cold_mean},
    {"state": "Warm", "latency": warm_mean}
])

plt.figure()

plt.bar(
    cold_warm_summary["state"],
    cold_warm_summary["latency"]
)

plt.xlabel("Lambda Invocation State")
plt.ylabel("Client Latency (ms)")
plt.title("Lambda Cold vs. Warm Invocation Latency")
plt.tight_layout()

plt.savefig(
    "figures/lambda_cold_vs_warm.png",
    dpi=300
)

plt.close()


burst_summary = pd.DataFrame([
    {
        "system": "Lambda",
        "average_latency": 2497.11,
        "p50": 2532.58,
        "p95": 2709.18,
        "p99": 2776.00,
        "throughput": 17.99,
        "error_rate": 0.00
    },
    {
        "system": "ECS",
        "average_latency": 765.58,
        "p50": 737.67,
        "p95": 1003.75,
        "p99": 1013.24,
        "throughput": 48.43,
        "error_rate": 0.00
    }
])

print("\nBurst summary:")
print(burst_summary)

burst_summary.to_csv(
    "tables/burst_summary.csv",
    index=False
)

# Burst experiment data:

burst_summary = pd.DataFrame([
    {
        "system": "Lambda",
        "average_latency": 2497.11,
        "p50": 2532.58,
        "p95": 2709.18,
        "p99": 2776.00,
        "throughput": 17.99,
        "error_rate": 0.00
    },
    {
        "system": "ECS",
        "average_latency": 765.58,
        "p50": 737.67,
        "p95": 1003.75,
        "p99": 1013.24,
        "throughput": 48.43,
        "error_rate": 0.00
    }
])

print("\nBurst summary:")
print(burst_summary)

burst_summary.to_csv(
    "tables/burst_summary.csv",
    index=False
)

# Generting burst latency figure:

burst_latency = pd.DataFrame({
    "metric": ["p50", "p95", "p99"],
    "Lambda": [2532.58, 2709.18, 2776.00],
    "ECS": [737.67, 1003.75, 1013.24]
})

x = range(len(burst_latency))
width = 0.35

plt.figure()

plt.bar(
    [i - width / 2 for i in x],
    burst_latency["Lambda"],
    width,
    label="Lambda"
)

plt.bar(
    [i + width / 2 for i in x],
    burst_latency["ECS"],
    width,
    label="ECS"
)

plt.xticks(
    list(x),
    burst_latency["metric"]
)

plt.xlabel("Latency Percentile")
plt.ylabel("Latency (ms)")
plt.title("Burst Latency at 50 Concurrent Requests")
plt.legend()
plt.tight_layout()

plt.savefig(
    "figures/burst_latency_comparison.png",
    dpi=300
)

plt.close()


# Generate burst throughput figure

plt.figure()

plt.bar(
    burst_summary["system"],
    burst_summary["throughput"]
)

plt.ylabel("Successful Throughput (requests/second)")
plt.title("Burst Throughput at 50 Concurrent Requests")
plt.tight_layout()

plt.savefig(
    "figures/burst_throughput_comparison.png",
    dpi=300
)

plt.close()

# Cost analysis


# Lambda configuration
lambda_memory_gb = 2

# Measured mean warm billed duration
lambda_warm_duration_seconds = 20.33 / 1000

# Lambda ARM pricing
lambda_gb_second_price = 0.0000133334
lambda_request_price = 0.20 / 1_000_000

lambda_cost_per_request = (
    lambda_memory_gb
    * lambda_warm_duration_seconds
    * lambda_gb_second_price
    + lambda_request_price
)

# ECS Fargate ARM pricing
ecs_vcpu_per_second = 0.0000089944
ecs_memory_gb_per_second = 0.0000009889

ecs_vcpu = 1
ecs_memory_gb = 2

# Public IPv4
public_ipv4_per_hour = 0.005

ecs_compute_per_hour = (
    ecs_vcpu * ecs_vcpu_per_second * 3600
    + ecs_memory_gb * ecs_memory_gb_per_second * 3600
)

ecs_hourly_cost = (
    ecs_compute_per_hour
    + public_ipv4_per_hour
)

hours_per_month = 730

ecs_monthly_cost = ecs_hourly_cost * hours_per_month

break_even_requests = (
    ecs_monthly_cost / lambda_cost_per_request
)

print("\nCost summary:")
print(
    f"Lambda warm cost per request: "
    f"${lambda_cost_per_request:.10f}"
)
print(
    f"Lambda cost per 1M warm requests: "
    f"${lambda_cost_per_request * 1_000_000:.2f}"
)
print(
    f"ECS hourly cost: "
    f"${ecs_hourly_cost:.5f}"
)
print(
    f"ECS monthly cost: "
    f"${ecs_monthly_cost:.2f}"
)
print(
    f"Break-even requests/month: "
    f"{break_even_requests:,.0f}"
)

# Generate cost crossover figure
monthly_requests = np.linspace(
    0,
    100_000_000,
    500
)

lambda_monthly_cost = (
    monthly_requests
    * lambda_cost_per_request
)

ecs_monthly_cost_line = np.full(
    len(monthly_requests),
    ecs_monthly_cost
)

plt.figure()

plt.plot(
    monthly_requests / 1_000_000,
    lambda_monthly_cost,
    label="Lambda"
)

plt.plot(
    monthly_requests / 1_000_000,
    ecs_monthly_cost_line,
    label="ECS Fargate"
)

plt.axvline(
    break_even_requests / 1_000_000,
    linestyle="--",
    alpha=0.6
)

plt.xlabel("Monthly Requests (millions)")
plt.ylabel("Estimated Monthly Cost ($)")
plt.title("Estimated Monthly Cost vs. Request Volume")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig(
    "figures/cost_crossover.png",
    dpi=300
)

plt.close()

# Save cost table:
request_levels = [
    100_000,
    1_000_000,
    10_000_000,
    50_000_000,
    100_000_000
]

cost_rows = []

for requests_per_month in request_levels:

    cost_rows.append({
        "monthly_requests": requests_per_month,
        "lambda_cost": (
            requests_per_month
            * lambda_cost_per_request
        ),
        "ecs_cost": ecs_monthly_cost
    })

cost_summary = pd.DataFrame(cost_rows)

cost_summary.to_csv(
    "tables/cost_summary.csv",
    index=False
)

print("\nMonthly cost comparison:")
print(cost_summary)


