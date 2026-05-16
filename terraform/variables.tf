variable "app_namespace" {
  description = "Kubernetes namespace for Online Boutique application"
  type        = string
  default     = "boutique"
}

variable "monitoring_namespace" {
  description = "Kubernetes namespace for monitoring stack"
  type        = string
  default     = "monitoring"
}

variable "environment" {
  description = "Environment label"
  type        = string
  default     = "production"
}

variable "grafana_admin_password" {
  description = "Grafana admin password"
  type        = string
  default     = "sre-capstone-2026"
  sensitive   = true
}
