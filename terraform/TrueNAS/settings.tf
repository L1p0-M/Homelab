
resource "truenas_system_general" "settings" {
  provider           = truenas
  ds_auth            = false
  kbdmap             = "hu"
  timezone           = "Europe/Budapest"
  ui_address         = ["0.0.0.0"]
  ui_allowlist       = []
  ui_certificate     = 1
  ui_consolemsg      = false
  ui_httpsport       = 443
  ui_httpsprotocols  = ["TLSv1.2", "TLSv1.3"]
  ui_httpsredirect   = true
  ui_port            = 80
  ui_v6address       = ["::"]
  ui_x_frame_options = "SAMEORIGIN"
  usage_collection   = false
}
