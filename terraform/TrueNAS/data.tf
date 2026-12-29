
data "sops_file" "secrets" {
  source_file = abspath("${path.root}/../../secrets/truenas.enc.yaml")
  input_type = "yaml"
}

data "sops_file" "cf_secrets" {
  source_file = abspath("${path.root}/../../secrets/cloudflare.enc.yaml")
  input_type = "yaml"
}