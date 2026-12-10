
resource "truenas_periodic_snapshot_task" "backup_snapshot" {
  provider       = truenas
  allow_empty    = true
  dataset        = "backuppool"
  enabled        = true
  exclude        = []
  lifetime_unit  = "WEEK"
  lifetime_value = 2
  naming_schema  = "auto-%Y-%m-%d_%H-%M"
  recursive      = false
  schedule = {
    begin  = "00:00"
    dom    = "*"
    dow    = "0"
    end    = "23:59"
    hour   = "0"
    minute = "0"
    month  = "*"
  }
}


resource "truenas_scrub_task" "scrub_dreiterra" {
  provider = truenas
  enabled  = true
  pool     = 1
  schedule = {
    dom    = "1"
    dow    = "*"
    hour   = "0"
    minute = "0"
    month  = "*"
  }
  threshold = 7
}


resource "truenas_scrub_task" "scrub_zweiterra" {
  provider = truenas
  enabled  = true
  pool     = 2
  schedule = {
    dom    = "1"
    dow    = "*"
    hour   = "0"
    minute = "0"
    month  = "*"
  }
  threshold = 7
}


resource "truenas_scrub_task" "scrub_zweiterra1" {
  provider = truenas
  enabled  = true
  pool     = 3
  schedule = {
    dom    = "1"
    dow    = "*"
    hour   = "0"
    minute = "0"
    month  = "*"
  }
  threshold = 7
}


resource "truenas_scrub_task" "scrub_vierterra" {
  provider = truenas
  enabled  = true
  pool     = 4
  schedule = {
    dom    = "1"
    dow    = "*"
    hour   = "0"
    minute = "0"
    month  = "*"
  }
  threshold = 7
}


resource "truenas_scrub_task" "scrub_backuppool" {
  provider = truenas
  enabled  = true
  pool     = 5
  schedule = {
    dom    = "1"
    dow    = "*"
    hour   = "0"
    minute = "0"
    month  = "*"
  }
  threshold = 7
}
