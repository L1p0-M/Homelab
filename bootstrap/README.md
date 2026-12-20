# Homelab Bootstrap & Disaster Recovery

This directory contains the automated **Disaster Recovery (DR) & Bootstrap script** (`bootstrap.py`) designed to provision and configure the entire Homelab infrastructure from scratch with a single command.

## What Does It Do?

`bootstrap.py` orchestrates the end-to-end deployment pipeline in the following sequence:

1. **Virtual Environment & Dependency Bootstrap:** Automatically sets up a local `.venv` virtual environment if needed, installs required Python dependencies (such as `python-dotenv`), and re-executes itself inside the virtual environment.
2. **Environment Validation & Dependencies:** Loads the `.env` file, checks distribution compatibility (supporting both **Arch Linux** and **Ubuntu/Debian** with automated CLI tool and repository setup for Terraform, Ansible, SOPS, and Age), and verifies required environment variables.
3. **Infrastructure Provisioning (Terraform):** Initializes and applies Terraform configurations across infrastructure modules, including dynamic configuration for TrueNAS and Nginx Proxy Manager (NPM) setups.
4. **Network Readiness Check:** Extracts guest IP addresses from Terraform outputs and waits until every provisioned host is reachable on the network.
5. **Configuration Management (Ansible):** Executes the main [`site.yml`](../ansible/site.yml) Ansible playbook to configure guests and deploy application stacks.

## Prerequisites

* **Arch Linux** or **Ubuntu/Debian**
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
   *(Note: The script will automatically handle virtual environment creation, pip dependency installation, and required system package installations with `sudo` permissions when needed.)*
