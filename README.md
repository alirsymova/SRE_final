# SRE Capstone — Production Readiness Review
**Student:** Irsymova Alina | **Group:** SE-2408 | **Course:** Site Reliability Engineering

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   minikube cluster                   │
│                                                     │
│  namespace: boutique          namespace: monitoring  │
│  ┌─────────────────┐         ┌───────────────────┐  │
│  │  Online Boutique │         │    Prometheus      │  │
│  │  (11 services)   │◄───────►│    Grafana         │  │
│  │                 │  scrape │    Alertmanager    │  │
│  │  frontend:30000 │         └───────────────────┘  │
│  └─────────────────┘                                │
└─────────────────────────────────────────────────────┘
         │                          │
    GitHub Actions CI/CD       Locust Load Test
```

## Quick Start (Day 1)

```powershell
# 1. Start cluster
minikube start --memory=4096 --cpus=4 --driver=docker

# 2. Enable metrics-server (required for HPA)
minikube addons enable metrics-server

# 3. Create namespaces
kubectl create namespace boutique
kubectl create namespace monitoring

# 4. Deploy Online Boutique
kubectl apply -f kubernetes/online-boutique.yaml -n boutique

# 5. Watch pods come up
kubectl get pods -n boutique -w

# 6. Access the shop (open in browser)
minikube service frontend -n boutique
```

## SLI / SLO Definitions

| SLI | SLO | Measurement |
|-----|-----|-------------|
| Availability | ≥ 99% uptime | `up{job="online-boutique"}` |
| Latency | p95 < 500ms | HTTP response time |
| Error Rate | < 1% 5xx responses | HTTP status codes |
| Throughput | Handle 200 RPS | Locust load test |

## Step-by-Step Guide

### Step 1: Infrastructure as Code (Terraform)
```powershell
cd terraform
terraform init
terraform plan
terraform apply -auto-approve
```
Provisions: namespaces, Prometheus stack via Helm.

### Step 2: CI/CD (GitHub Actions)
- Push to `main` → validates configs → builds Docker image → deploys to cluster
- See `.github/workflows/ci-cd.yaml`

### Step 3: Observability
```powershell
# Grafana (admin/sre-capstone-2026)
kubectl port-forward -n monitoring svc/prometheus-stack-grafana 3000:80

# Prometheus
kubectl port-forward -n monitoring svc/prometheus-stack-kube-prometheus-prometheus 9090:9090

# Alertmanager
kubectl port-forward -n monitoring svc/prometheus-stack-kube-prometheus-alertmanager 9093:9093
```

### Step 4: Load Testing & HPA
```powershell
# Install locust
pip install locust

# Run load test
locust -f locust/locustfile.py --host=http://$(minikube ip):30000 --users 100 --spawn-rate 10 --run-time 3m

# Watch HPA scale in another terminal
kubectl get hpa -n boutique -w
```

## Project Structure

```
sre-capstone/
├── terraform/          # IaC — provisions namespaces + monitoring
│   ├── main.tf
│   ├── variables.tf
│   └── terraform.tfvars
├── kubernetes/         # K8s manifests
│   ├── online-boutique.yaml
│   └── hpa.yaml
├── monitoring/         # Prometheus + Grafana + Alertmanager config
│   └── prometheus-stack-values.yaml
├── locust/             # Load testing
│   └── locustfile.py
├── .github/workflows/  # CI/CD pipeline
│   └── ci-cd.yaml
└── docs/               # Screenshots and report
```
