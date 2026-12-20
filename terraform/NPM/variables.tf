
variable npm_username {
  type        = string
  description = "NPM username"
  sensitive   = true
  default     = null
}

variable npm_password {
  type        = string
  description = "NPM password"
  sensitive   = true
  default     = null
}
