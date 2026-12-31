
data "sops_file" "secrets" {
  source_file = abspath("${path.root}/../../secrets/cloudflare.enc.yaml")
  input_type = "yaml"
}
