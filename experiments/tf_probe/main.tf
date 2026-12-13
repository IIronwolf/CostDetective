
terraform {
  required_providers {
    null = {
      source  = "hashicorp/null"
      version = "~> 3.2"
    }
  }
}

variable "max_nodes" {
  description = "Maximum number of Kubernetes worker nodes"
  type        = number
  default     = 5
}

resource "null_resource" "node_capacity" {
  triggers = {
    max_nodes = var.max_nodes
  }
}

output "configured_max_nodes" {
  value = var.max_nodes
}
