
resource "truenas_user" "main_user" {
  provider               = truenas
  email                  = data.sops_file.secrets.data["truenas.users.my_user.email"]
  full_name              = "Lipovics Martin"
  group                  = 45
  group_create           = true
  groups                 = [109]
  home                   = "/mnt/backuppool/Martin"
  locked                 = false
  password               = data.sops_file.secrets.data["truenas.users.my_user.password"]
  password_disabled      = false
  password_wo_version    = null
  shell                  = "/bin/sh"
  smb                    = true
  ssh_password_enabled   = false
  sshpubkey              = data.sops_file.secrets.data["users.my_user.ssh_key"]
  sudo_commands          = ["ALL"]
  sudo_commands_nopasswd = []
  uid                    = 1000
  username               = data.sops_file.secrets.data["truenas.users.my_user.name"]
  webshare               = false
}


resource "truenas_user" "family_user" {
  provider               = truenas
  full_name              = "Lipovics Sándor"
  email                  = data.sops_file.secrets.data["truenas.users.family_user.email"]
  group                  = 109
  group_create           = true
  groups                 = []
  home                   = "/mnt/backuppool/Apa"
  locked                 = false
  password               = null
  password_disabled      = false
  password_wo_version    = null
  shell                  = "/usr/sbin/nologin"
  smb                    = true
  ssh_password_enabled   = false
  sudo_commands          = []
  sudo_commands_nopasswd = []
  uid                    = 3000
  username               = data.sops_file.secrets.data["truenas.users.family_user.name"]
  webshare               = false
}
