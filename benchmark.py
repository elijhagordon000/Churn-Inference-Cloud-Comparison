from concurrent.futures import ThreadPoolExecutor, as_completed
import statistics
import math
import argparse
import json
import time
import csv
import requests




def percentile(values, percent):
    sorted_values = sorted(values)
    index = math.ceil((percent / 100) * len(sorted_values)) - 1
    return sorted_values[index]

def send_request(request_number, url, customer):
    start = time.perf_counter()

    try:
        response = requests.post(
            url,
            json=customer,
            timeout=120
        )
        aws_request_id = response.headers.get("x-amzn-requestid")

        end = time.perf_counter()

        return {
            "request_number": request_number,
            "system": args.system,
            "concurrency": args.concurrency,
            "status_code": response.status_code,
            "latency_ms": (end - start) * 1000,
            "aws_request_id": aws_request_id
        }
    except requests.RequestException:
        end = time.perf_counter()

        return {
            "request_number": request_number,
            "system": args.system,
            "concurrency": args.concurrency,
            "status_code": "ERROR",
            "latency_ms": (end - start) * 1000,
            "aws_request_id": ""
            }

parser = argparse.ArgumentParser()

parser.add_argument(
    "--url",
    required=True,
    help="Inference endpoint to benchmark"
)

parser.add_argument(
    "--requests",
    type=int,
    default=10,
    help="Number of requests to send"
)

parser.add_argument(
    "--output",
    default="benchmark_results.csv",
    help="CSV file for raw benchmark results"
)

parser.add_argument(
    "--concurrency",
    type=int,
    default=1,
    help="Number of simultaneous requests"
)

parser.add_argument(
    "--system",
    required=True,
    choices=["lambda","ecs"],
    help="System being benchmarked"
)


#Burst experiment data




args = parser.parse_args()

with open("customer.json", "r") as file:
    customer = json.load(file)

latencies = []
successful_latencies = []
results = []

successful_requests = 0
failed_requests = 0

benchmark_start = time.perf_counter()

benchmark_start = time.perf_counter()

with ThreadPoolExecutor(max_workers=args.concurrency) as executor:

    futures = []

    for i in range(args.requests):
        future = executor.submit(
            send_request,
            i + 1,
            args.url,
            customer
        )

        futures.append(future)

    for future in as_completed(futures):

        result = future.result()

        request_number = result["request_number"]
        status_code = result["status_code"]
        latency_ms = result["latency_ms"]

        results.append(result)
        latencies.append(latency_ms)

        if status_code == 200:
            successful_requests += 1
            successful_latencies.append(latency_ms)
        else:
            failed_requests += 1

        print(
            f"Request {request_number}: "
            f"status={status_code}, "
            f"latency={latency_ms:.2f} ms"
        )

benchmark_end = time.perf_counter()

with open(args.output, "w", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "request_number",
            "system",
            "concurrency",
            "status_code",
            "latency_ms",
            "aws_request_id"
        ]
    )
    writer.writeheader()
    writer.writerows(results)

total_time = benchmark_end - benchmark_start
attempted_throughput = args.requests / total_time
successful_throughput = successful_requests / total_time
error_rate = (failed_requests / args.requests) * 100




mean_latency = statistics.mean(successful_latencies)

p50_latency = percentile(successful_latencies, 50)
p95_latency = percentile(successful_latencies, 95)
p99_latency = percentile(successful_latencies, 99)

print("\n--- Summary ---")
print(f"Successful requests: {successful_requests}")
print(f"Failed requests: {failed_requests}")
print(f"Total benchmark time: {total_time:.2f} seconds")
print(f"Requests: {len(latencies)}")
print(f"Average latency: {mean_latency:.2f} ms")
print(f"p50 latency: {p50_latency:.2f} ms")
print(f"p95 latency: {p95_latency:.2f} ms")
print(f"p99 latency: {p99_latency:.2f} ms")
print(f"Attempted throughput: {attempted_throughput:.2f} requests/second")
print(f"Successful throughput: {successful_throughput:.2f} requests/second")
print(f"Error rate: {error_rate:.2f}%")
