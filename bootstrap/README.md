# Homelab Bootstrap & Disaster Recovery

This directory contains the automated **Disaster Recovery (DR) & Bootstrap script** (`bootstrap.py`) designed to provision and configure the entire Homelab infrastructure from scratch with a single command.

## What Does It Do?

`bootstrap.py` orchestrates the end-to-end deployment pipeline in the following sequence:

1. **Dependency Check & Installation:** Verifies that required CLI tools (`terraform`, `ansible`, `sops`, `age`, etc.) and `ansible-galaxy` collections are installed on the host system, installing any missing packages automatically.
2. **Environment Validation:** Loads the `.env` file and verifies that all required environment variables and secrets (e.g., Proxmox credentials, SSH keys, SOPS Age keys) are properly configured.
3. **Infrastructure Provisioning (Terraform):** Initializes and applies the Terraform configurations to download cloud-init templates and spin up all VMs and LXC containers across the Proxmox nodes.
4. **Network Readiness Check:** Extracts the guest IP addresses directly from the Terraform outputs and waits until every provisioned host is reachable on the network.
5. **Configuration Management (Ansible):** Executes the main [`site.yml`](../ansible/site.yml) Ansible playbook to configure the newly created guests and deploy all application stacks.

## Prerequisites

* **Arch Linux** (see compatibility warning below)
* Python 3.10+
* Valid Cloudflare R2/AWS/Terraform backend Access/Secret keys
* Your private **SOPS Age key** to decrypt repository secrets
* SSH Private key to the guests
* Ansible Vault password

## Usage

1. **Clone the repository and navigate to the bootstrap directory:**
   ```bash
   git clone https://github.com/L1p0-M/Homelab.git
   cd Homelab/bootstrap
   ```

2. **Create and configure your `.env` file:**
   Copy the provided template and fill in all required values:
   ```bash
   cp .env.template .env
   nano .env
   ```

3. **Run the bootstrap script:**
   ```bash
   python3 bootstrap.py
   ```
   *(Note: You may be prompted for your `sudo` password during the initial dependency installation step.)*

> [!WARNING]
> **OS Compatibility Notice:** The automatic dependency installer in `bootstrap.py` currently only supports **Arch Linux** (`pacman`). Running the script on Debian or Ubuntu will intentionally raise a `NotImplementedError`. Support for `apt`-based distributions is tracked as a future enhancement.