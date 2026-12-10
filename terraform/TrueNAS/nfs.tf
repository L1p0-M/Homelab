
resource "truenas_nfs_config" "nfs_config" {
  provider          = truenas
  allow_nonroot     = false
  bindip            = ["192.168.1.90"]
  mountd_log        = false
  mountd_port       = 0
  protocols         = ["NFSV3", "NFSV4"]
  rdma              = false
  rpclockd_port     = 0
  rpcstatd_port     = 0
  servers           = 0
  statd_lockd_log   = false
  userd_manage_gids = false
  v4_krb            = false
}


resource "truenas_nfs_share" "dreiterra" {
  provider         = truenas
  enabled          = true
  expose_snapshots = false
  hosts            = []
  networks         = ["192.168.1.0/24"]
  path             = "/mnt/dreiterra"
  ro               = false
  security         = []
}


resource "truenas_nfs_share" "zweiterra" {
  provider         = truenas
  enabled          = true
  expose_snapshots = false
  hosts            = []
  networks         = ["192.168.1.0/24"]
  path             = "/mnt/zweiterra"
  ro               = false
  security         = []
}


resource "truenas_nfs_share" "zweiterra1" {
  provider         = truenas
  enabled          = true
  expose_snapshots = false
  hosts            = []
  networks         = ["192.168.1.0/24"]
  path             = "/mnt/zweiterra1"
  ro               = false
  security         = []
}


resource "truenas_nfs_share" "vierterra" {
  provider         = truenas
  enabled          = true
  expose_snapshots = false
  hosts            = []
  networks         = []
  path             = "/mnt/vierterra"
  ro               = false
  security         = []
}


resource "truenas_nfs_share" "backuppool" {
  provider         = truenas
  enabled          = true
  expose_snapshots = false
  hosts            = []
  networks         = []
  path             = "/mnt/backuppool"
  ro               = false
  security         = []
}
