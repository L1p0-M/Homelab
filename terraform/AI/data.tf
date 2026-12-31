
data "sops_file" "user_secrets" {
  source_file = abspath("${path.root}/../../secrets/users.enc.yaml")
  input_type = "yaml"
}

data "sops_file" "node_secrets" {
  source_file = abspath("${path.root}/../../secrets/nodes.enc.yaml")
  input_type = "yaml"
}