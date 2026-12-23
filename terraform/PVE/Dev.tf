module "dev-env" {
    source = "../modules/proxmox-vm"
    node_config = var.node_config
    depends_on = [module.bootstrap]

    ansible_groups = ["docker_hosts", "dev"]

    config = {
        vm_id          = 900
        template_vm_id = 999
        vm_name        = "Dev-Environment"
        cpu_cores      = 4
        memory_mb      = 8192
        ip_address     = "192.168.1.251/24"
        network_bridge = "vmbr0"
        tags = [
            "docker",
            "ubuntu",
            "linux",
            "dev",
        ]
        scsi_hardware    = "virtio-scsi-pci"
        disk = [
            { 
                disk_size_gb  = 32
                iothread      = false
                storage_name = "local-lvm"
                interface    = "scsi0"
                ssd          = true
            }
        ]
    }
}