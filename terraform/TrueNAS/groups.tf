
resource "truenas_group" "main_group" {
  provider               = truenas
  gid                    = 1000
  name                   = data.sops_file.secrets.data["truenas.users.my_user.name"]
  smb                    = false
  sudo_commands          = []
  sudo_commands_nopasswd = []
  users                  = [35]
}


resource "truenas_group" "family_group" {
  provider               = truenas
  gid                    = 3000
  name                   = data.sops_file.secrets.data["truenas.users.family_user.name"]
  smb                    = false
  sudo_commands          = []
  sudo_commands_nopasswd = []
  users                  = [72, 35]
}
