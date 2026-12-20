terraform {
  required_version = ">= 1.6.0"
  
  required_providers {
    nginxproxymanager = {
      source  = "Sander0542/nginxproxymanager"
      version = ">= 1.3.0"
    }
    sops = {
      source  = "carlpett/sops"
      version = "~> 1.1"
    }
  }
}

provider "nginxproxymanager" {
  url      = data.sops_file.secrets.data["npm.url"]
  username = var.npm_username != null ? var.npm_username : data.sops_file.secrets.data["npm.username"]
  password = var.npm_password != null ? var.npm_password : data.sops_file.secrets.data["npm.password"]
}