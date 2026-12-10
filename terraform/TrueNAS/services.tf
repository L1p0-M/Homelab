
resource "truenas_service" "smb_service" {
  provider = truenas
  enabled  = true
  name     = "cifs"
  running  = true
}


resource "truenas_service" "iscsi_service" {
  provider = truenas
  enabled  = false
  name     = "iscsitarget"
  running  = false
}


resource "truenas_service" "nfs_service" {
  provider = truenas
  enabled  = true
  name     = "nfs"
  running  = true
}


resource "truenas_service" "ssh_service" {
  provider = truenas
  enabled  = true
  name     = "ssh"
  running  = true
}


resource "truenas_service" "smart_service" {
  provider = truenas
  enabled  = true
  name     = "smartd"
  running  = true
}
