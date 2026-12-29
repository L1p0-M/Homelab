terraform {
  required_providers {
    truenas = {
      source  = "truenas/truenas"
      version = "~> 1.12.0"
    }
    sops = {
      source  = "carlpett/sops"
      version = "~> 1.1"
    }
  }
}

provider "truenas" {
  endpoint = data.sops_file.secrets.data["endpoint"]
  api_key  = var.truenas_api_key != null ? var.truenas_api_key : data.sops_file.secrets.data["api_key"]
  insecure = true
  username = data.sops_file.secrets.data["user"]
}

