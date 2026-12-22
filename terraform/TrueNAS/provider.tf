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
  endpoint = data.sops_file.secrets.data["truenas.endpoint"]
  api_key  = var.truenas_api_key != null ? var.truenas_api_key : data.sops_file.secrets.data["truenas.api_key"]
  insecure = true
  username = data.sops_file.secrets.data["truenas.user"]
}

