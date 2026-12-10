
resource "truenas_smb_config" "smb_config" {
  provider          = truenas
  aapl_extensions   = false
  bindip            = []
  debug             = false
  description       = "TrueNAS Server"
  dirmask           = "DEFAULT"
  encryption        = "DEFAULT"
  filemask          = "DEFAULT"
  guest             = "nobody"
  localmaster       = true
  multichannel      = false
  netbiosalias      = []
  netbiosname       = "truenas"
  ntlmv1_auth       = false
  search_protocols  = []
  stateful_failover = false
  syslog            = false
  unixcharset       = "UTF-8"
  workgroup         = "WORKGROUP"
}


resource "truenas_smb_share" "dreiterra" {
  provider = truenas
  abe      = false
  audit = {
    enable      = false
    ignore_list = []
    watch_list  = []
  }
  browsable         = true
  enabled           = true
  name              = "dreiterra"
  path              = "/mnt/dreiterra"
  purpose           = "DEFAULT_SHARE"
  ro                = false
}


resource "truenas_smb_share" "vierterra" {
  provider = truenas
  abe      = false
  audit = {
    enable      = false
    ignore_list = []
    watch_list  = []
  }
  browsable         = true
  enabled           = true
  name              = "vierterra"
  path              = "/mnt/vierterra"
  purpose           = "DEFAULT_SHARE"
  ro                = false
}


resource "truenas_smb_share" "zweiterra" {
  provider = truenas
  abe      = false
  audit = {
    enable      = false
    ignore_list = []
    watch_list  = []
  }
  browsable         = true
  enabled           = true
  name              = "zweiterra"
  path              = "/mnt/zweiterra"
  purpose           = "DEFAULT_SHARE"
  ro                = false
}


resource "truenas_smb_share" "zweiterra1" {
  provider = truenas
  abe      = false
  audit = {
    enable      = false
    ignore_list = []
    watch_list  = []
  }
  browsable         = true
  enabled           = true
  name              = "zweiterra1"
  path              = "/mnt/zweiterra1"
  purpose           = "DEFAULT_SHARE"
  ro                = false
}


resource "truenas_smb_share" "backuppool" {
  provider = truenas
  abe      = false
  audit = {
    enable      = false
    ignore_list = []
    watch_list  = []
  }
  browsable         = true
  enabled           = true
  name              = "backuppool"
  path              = "/mnt/backuppool"
  purpose           = "DEFAULT_SHARE"
  ro                = false
}


resource "truenas_smb_share" "proxmox" {
  provider = truenas
  abe      = false
  audit = {
    enable      = false
    ignore_list = []
    watch_list  = []
  }
  browsable         = true
  enabled           = true
  name              = "proxmox"
  path              = "/mnt/backuppool/Szerver/proxmox"
  purpose           = "DEFAULT_SHARE"
  ro                = false
}
