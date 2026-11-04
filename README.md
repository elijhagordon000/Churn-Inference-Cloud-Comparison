# Churn-Inference-Cloud-Comparison
Abstract:
This project evaluates the performance and cost tradeoffs between function based serverless
computing and container based deployment for serving a machine learning inference workload.
I will use an existing customer churn prediction model and inference pipeline as a fixed
workload and deploy the same model using two cloud architectures. The systems will be
evaluated under different request rates and traffic patterns using metrics including p50, p95, and
p99 latency, throughput, cold-start latency, error rate, and cost per 1,000 or 10,000 predictions.
The goal is to determine under what workload conditions serverless inference is more cost
effective and when a continuously running containerized service becomes preferable. The
project focuses on cloud architecture and systems performance rather than model accuracy.
Motivation:
The best architecture depends heavily on workload characteristics. Function as a Service
platforms such as AWS Lambda or Azure Functions are interesting because they require little
infrastructure management, automatically scale, and can scale toward zero when idle. However,
they may introduce cold-start latency and can become expensive under sustained workloads.
Container based services keep an inference server running continuously. This can reduce
latency and avoid repeated cold starts, but the system may incur costs even during periods of
little or no traffic.