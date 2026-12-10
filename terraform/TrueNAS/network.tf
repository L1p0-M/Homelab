
resource "truenas_network_interface" "network_iface" {
  provider = truenas
  aliases = [
    {
      address = "192.168.1.90"
      netmask = 24
      type    = "INET"
    },
  ]
  bridge_members = []
  ipv4_dhcp      = false
  ipv6_auto      = false
  lag_ports      = []
  mtu            = 1500
  name           = "ens18"
  type           = "PHYSICAL"
  vlan_tag       = 0
}


resource "truenas_network_config" "network_config" {
  provider    = truenas
  domain      = data.sops_file.secrets.data["cloudflare.domain_name"]
  domains     = []
  hostname    = "truenas"
  hosts       = []
  ipv4gateway = "192.168.1.254"
  nameserver1 = "192.168.1.254"
  service_announcement = {
    mdns    = true
    netbios = false
    wsd     = true
  }
}



