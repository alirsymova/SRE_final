terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.25"
    }
    helm = {
      source  = "hashicorp/helm"
      version = "~> 2.12"
    }
  }
}

provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = "minikube"
}

provider "helm" {
  kubernetes {
    config_path    = "~/.kube/config"
    config_context = "minikube"
  }
}

# ─────────────────────────────────────────
# Namespaces
# ─────────────────────────────────────────

resource "kubernetes_namespace" "boutique" {
  metadata {
    name = var.app_namespace
    labels = {
      managed-by  = "terraform"
      environment = var.environment
      project     = "sre-capstone"
    }
  }
}

resource "kubernetes_namespace" "monitoring" {
  metadata {
    name = var.monitoring_namespace
    labels = {
      managed-by = "terraform"
      purpose    = "observability"
    }
  }
}

# ─────────────────────────────────────────
# Prometheus + Grafana + Alertmanager stack
# ─────────────────────────────────────────

resource "helm_release" "prometheus_stack" {
  name       = "prometheus-stack"
  repository = "https://prometheus-community.github.io/helm-charts"
  chart      = "kube-prometheus-stack"
  namespace  = kubernetes_namespace.monitoring.metadata[0].name
  version    = "56.21.2"
  wait       = true
  timeout    = 600

  values = [file("${path.module}/../monitoring/prometheus-stack-values.yaml")]

  depends_on = [kubernetes_namespace.monitoring]
}

# ─────────────────────────────────────────
# Outputs
# ─────────────────────────────────────────

output "app_namespace" {
  value       = kubernetes_namespace.boutique.metadata[0].name
  description = "Kubernetes namespace for the application"
}

output "monitoring_namespace" {
  value       = kubernetes_namespace.monitoring.metadata[0].name
  description = "Kubernetes namespace for monitoring"
}

output "grafana_access" {
  value       = "kubectl port-forward -n ${var.monitoring_namespace} svc/prometheus-stack-grafana 3000:80"
  description = "Command to access Grafana dashboard"
}

output "prometheus_access" {
  value       = "kubectl port-forward -n ${var.monitoring_namespace} svc/prometheus-stack-kube-prometheus-prometheus 9090:9090"
  description = "Command to access Prometheus UI"
}
