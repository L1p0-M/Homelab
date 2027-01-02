<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-white.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/logo-black.png">
  <img alt="L1p0 Industries logo" src="assets/logo-white.png">
</picture>

# Homelab Infrastructure
Welcome to the documentation and configuration repository for my self-hosted 4-node physical server cluster. This infrastructure powers my private cloud, automated disaster recovery pipelines, custom AI workloads, and CI/CD pipelines. Click [here](https://portfolio.l1p0-industries.hu/homelab-details.html) for an in-depth overview.
 

[![Run Ansible Playbook / Deploy Services](https://img.shields.io/github/actions/workflow/status/L1p0-M/Homelab/deploy_ansible.yml?style=flat-square&logo=ansible&logoColor=white&labelColor=0f1410&color=%23005082&label=Run%20Ansible%20Playbook%20%2F%20Deploy%20Services)](https://github.com/L1p0-M/Homelab/actions/workflows/deploy_ansible.yml)
[![Deploy/Update Infrastructure](https://img.shields.io/github/actions/workflow/status/L1p0-M/Homelab/infra_plan_deploy.yml?style=flat-square&logo=proxmox&logoColor=white&labelColor=0f1410&color=%23005082&label=Deploy%20%2F%20Update%20Infrastructure)](https://github.com/L1p0-M/Homelab/actions/workflows/infra_plan_deploy.yml)


[![Terraform](https://img.shields.io/badge/Terraform-IaC-378144?style=flat-square&logo=terraform&logoColor=white&labelColor=0f1410&color=%23005082)](https://www.terraform.io)
[![Ansible](https://img.shields.io/badge/Ansible-IaC-378144?style=flat-square&logo=ansible&logoColor=white&labelColor=0f1410&color=%23005082)](https://docs.ansible.com)

[![Last Commit](https://img.shields.io/github/last-commit/L1p0-M/Homelab?style=flat-square&logo=github&logoColor=white&labelColor=0f1410&color=%23005082)](https://github.com/L1p0-M/Homelab/commits/main)
[![License: MIT](https://img.shields.io/github/license/L1p0-M/Homelab?style=flat-square&logo=github&logoColor=white&labelColor=0f1410&color=%23005082)](LICENSE)
![Protected by](https://img.shields.io/badge/Protected%20by-Gitleaks-378144?style=flat-square&logo=github&logoColor=white&labelColor=0f1410&color=%23005082)

</div>


---

## Repository Structure

```
Homelab/
├── .github/workflows/         # Workflows and Scripts
│   ├── templates/             # Jinja2 templates for host Readmes, etc.
│   ├── scripts/               # Helper scripts for the workflows
│   ├── checks.yml             # PR Checks
│   ├── deploy_ansible.yml     # Deploy services on merge
│   ├── infra_plan_deploy.yml  # Plan & Deploy infrastructure changes
│   ├── post_merge.yml         # Auto Update Inventory, Host-Vars etc.
│   ├── recreate_dev.yml       # Recreate DEV environment with a clean state 
│   └── run_ansible.yml        # Reusable workflow that runs site.yml
│
├── terraform/                 # Infrastructure management
│   ├── modules/               # Reusable infrastructure modules
│   │   ├── proxmox-vm/        # Proxmox VM configuration template
│   │   ├── proxmox-lxc/       # Proxmox LXC container template
│   │   ├── proxmox-bootstrap/ # Cloud-init VM template for bootstrapping
│   │   ├── cloudflare/        # DNS & Cloudflare management
│   │   └── nginxproxymanager/ # Reverse Proxy records management
│   ├── PVE/                   # PVE node configurations
│   ├── AI/                    # AI node configuration
│   ├── Cloudflare/            # DNS zones & records management
│   ├── NPM/                   # Private and Public Reverse Proxy Records
│   └── TrueNAS/               # TrueNAS configs (Shares, Users, etc.)
│
├── ansible/                   # System configurations
│   ├── roles/                 # Modular role collection
│   │   ├── base/              # Basic System configs, SSH, packages
│   │   ├── ddns/              # Cloudflare DDNS client
│   │   ├── docker_host/       # Docker setup + stack deployment
│   │   ├── printer/           # CUPS/SANE print server
│   │   ├── ups/               # NUT UPS monitoring
│   │   └── vpn/               # WireGuard VPN configuration
│   ├── group_vars/            # Shared variables per group
│   ├── host_vars/             # Per-node variables (eg. Docker Stacks)
│   ├── site.yml               # Main Ansible Playbook
│   ├── release_upgrade.yml    # Release Upgrade Playbook
│   ├── inventory.ini          # Auto-generated Ansible Host Inventory
│   ├── requirements.yml       # Playbook requirements from ansible-galaxy
│   └── ansible.cfg            # Ansible config file
│
├── bootstrap/                 # Disaster recovery
│   ├── bootstrap.py           # Automated DR Script (from zero to  hero)
│   └── .env.template          # .env file template for the DR Script
│
├── PVE/                       # Configs & Documentation of the Main Node
├── AI/                        # Configs & Documentation of the AI Node
├── secrets/                   # SOPS Encrypted Infrastructure secrets
├── dashboards/                # Grafana Dashboards
├── assets/                    # Repo assets
├── .gitignore                 # gitignore file
├── renovate.json              # Renovate auto-update config
└── LICENSE                    # MIT License
```

---



## Hardware & Node Architecture

| Node | Model & Hardware | Hypervisor / OS | Key Roles & Workloads | Storage Setup | IP |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **PVE** | Supermicro H12SSL-I<br>`AMD EPYC 7252 (8C/16T)` / `128GB DDR4 ECC` | Proxmox VE | **Primary Compute & NAS**<br>• TrueNAS VM (PCIe Passthrough)<br>• Docker Prod (40+ Containers)<br>• Self-Hosted CI/CD Runner<br>• Home Assistant VM<br>• Media Server VM<br>• Monitoring VM & Grafana<br>•Wireguard VPN LXC<br>•Print & Scan Server VM (USB Passthrough)<br>• Cloudflare DDNS Updater LXC | **ZFS Mirror**<br>• Pools: 2x3TB + 2x2TB + 2x2TB + 2x4TB + 2x1TB<br>• Direct Passthrough LSI HBA connected to Supermicro JBOD | **IPMI:** 192.168.1.44<br>**IP:** 192.168.1.200 | 
| **BACKUP** | Supermicro X8SIL-F<br>`INTEL XEON L3426 (4C/8T)` / `12GB DDR3 ECC` | Proxmox VE | **Backup Target & Disaster Recovery**<br>• Automated WoL Target<br>• ZFS Replication & Rsync Receiver | High-Capacity ZFS Backup Pool | **IPMI:** 192.168.1.45<br>**IP:** 192.168.1.201 | 
| **FIREWALL** | Asus P10S-M <br>`INTEL XEON E3-1270 V6 (4C/8T)` / `16GB DDR4` | Proxmox VE | **Firewall/Router/VLAN/DNS**<br>• OPNSense VM with NIC Passthrough  | 256GB 2,5" SSD | **IP:** 192.168.1.202 | 
| **AI** | Supermicro X10DRC-LN4+<br>`2x INTEL XEON E5-2637 V3 (8C/16T)` / `128GB DDR4 ECC` / `RTX 3060 12GB` | Proxmox VE | **AI Workloads**<br>• Local LLM Hosting<br>• GPU Acceleration Passthrough | 128GB NVME SSD | **IPMI:** 192.168.1.46<br>**IP:** 192.168.1.203 | 
| **UPS** | Zinto UPS<br>`ZINTO800` | Dedicated NUT LXC on PVE (Debian)<br>**USB Passthrough** | **Power Redundancy & Protection**<br>• Network UPS Tools (NUT)<br>• Automated Graceful Shutdown Trigger | |**NUT IP:** 192.168.1.53 | 

---

## Disaster Recovery & Backup Strategy (3-2-1 Rule)

### Bootstrap & Disaster Recovery

The repo contains an **automated Disaster Recovery (DR) & Bootstrap script** designed to provision and configure the entire Homelab infrastructure **from scratch** with a single command. Read more about it [here](bootstrap/)

### Backup Strategy

Data integrity and high availability are core priorities of this homelab architecture:

* **Primary On-Site Backups:** The **PVE** node backs up local workloads directly to its local ZFS mirror pool 3 times a week.
* **Cold Offline Backup (Local Storage):** Once a week, the primary **PVE** node executes an automated backup of all critical VMs and LXC containers to a physically attached external hard drive.
* **Automated WoL & Remote Backup Workflow:** 
  * The **BACKUP** node remains powered off to save energy. 
  * Every Sunday, a scheduled cronjob on the primary PVE node executes an orchestration script that powers on the BACKUP node via **IPMI**.
  * Once the BACKUP node is online and pingable, a pull process triggers: **Rsync** syncs the latest ZFS snapshots, followed by a full **ZFS dataset replication**.
  * Upon successful replication, the script automatically triggers a graceful shutdown of the BACKUP node.
* **Offsite Backup:** Critical configuration files, databases, and core data are encrypted and pushed offsite weekly via custom scripts using **Rclone**.

---

## Monitoring, Alerting & Observability

System health and performance are continuously tracked via a centralized observability stack:

**Metrics Collection:** Prometheus + Node Exporters (PVE, Docker, IPMI, NUT metrics, etc.).

**Log Collection:** Centralized Log collection across every host and docker container with `Loki` and `Alloy`. 

**Visualization:** Grafana dashboards for monitoring CPU/RAM/Network usage, ZFS pool and UPS status, hardware temperatures.

**Alerting:** E-Mail / SMS notifications for critical events (e.g., ZFS degraded state, high temperatures, UPS battery alerts, Failed Tasks).

---

## AI Workloads & Local Inference

The purpose-built AI node enables local inference for private LLMs and AI models in a privacy-focused environment:

**Hardware Passthrough:** Direct PCIe passthrough assigns the NVIDIA RTX 3060 (12GB VRAM) to the designated AI LXCs.

**Engine:** llama.cpp for model orchestration (Qwen3.6-35B-A3B with my own QLoRA adapter).

**Integration:** Integrated with internal services (Open-WebUI, Home Assistant, N8N).

---

## Secrets Management

All sensitive data is encrypted with **SOPS+age**, and stored inside `.env.enc` and `secrets.enc.yaml` files. The workflows & DR script decrypt them at runtime using the provided key.

### Required Repository Secrets

* `BOT_TOKEN` — The GitHub `fine-grained` token of your bot account (for PRs)
* `CF_ACCESS_KEY_ID` — Access key id for `Cloudflare R2` storage
* `CF_SECRET_ACCESS_KEY` — Secret Access key for `Cloudflare R2` storage
* `SOPS_AGE_KEY` — Age Key for decrypting the `SOPS` encrypted files
* `SSH_PRIVATE_KEY` — Private Key for Ansible deploy user

---

## License

This project is licensed under the [MIT License](LICENSE).
