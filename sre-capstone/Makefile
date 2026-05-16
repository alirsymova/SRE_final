# SRE Capstone — Command Reference
# Run these in order for first-time setup

.PHONY: help setup deploy monitoring load-test destroy

help:
	@echo "SRE Capstone Makefile"
	@echo "====================="
	@echo "make setup       — Start minikube + enable addons"
	@echo "make deploy      — Deploy Online Boutique + Terraform"
	@echo "make monitoring  — Open Grafana and Prometheus UIs"
	@echo "make load-test   — Run Locust load test"
	@echo "make status      — Check all pods and HPAs"
	@echo "make destroy     — Tear down everything"

setup:
	minikube start --memory=4096 --cpus=4 --driver=docker
	minikube addons enable metrics-server
	minikube addons enable ingress
	kubectl create namespace boutique --dry-run=client -o yaml | kubectl apply -f -
	kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -
	helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
	helm repo update

deploy:
	kubectl apply -f kubernetes/online-boutique.yaml -n boutique
	kubectl apply -f kubernetes/hpa.yaml -n boutique
	cd terraform && terraform init && terraform apply -auto-approve

monitoring:
	@echo "Opening Grafana (admin / sre-capstone-2026)..."
	kubectl port-forward -n monitoring svc/prometheus-stack-grafana 3000:80 &
	@echo "Opening Prometheus..."
	kubectl port-forward -n monitoring svc/prometheus-stack-kube-prometheus-prometheus 9090:9090 &
	@echo "Opening Alertmanager..."
	kubectl port-forward -n monitoring svc/prometheus-stack-kube-prometheus-alertmanager 9093:9093 &

load-test:
	pip install locust --break-system-packages -q
	locust -f locust/locustfile.py \
		--host=http://$(shell minikube ip):30000 \
		--users 100 --spawn-rate 10 \
		--run-time 3m --headless \
		--csv=docs/locust_results

status:
	@echo "=== Pods ==="
	kubectl get pods -n boutique
	@echo "=== HPA ==="
	kubectl get hpa -n boutique
	@echo "=== Services ==="
	kubectl get svc -n boutique

destroy:
	cd terraform && terraform destroy -auto-approve
	minikube stop
