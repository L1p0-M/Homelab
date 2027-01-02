# Grafana Dashboards (Git Sync)

This directory stores the version-controlled **Grafana dashboard definitions** managed through Grafana's built-in **Git Sync** integration. Keeping dashboards in Git ensures they are reviewed, reproducible, and automatically restored during disaster recovery instead of living only inside Grafana's local database.

## Included Dashboards

- **Docker:** Container resource usage and runtime metrics (Prometheus + cAdvisor)
- **Logs:** Centralized log exploration and filtering across Debian-based hosts (Loki + Alloy)
- **Node Exporter:** Host-level CPU, memory, disk, and network telemetry
- **Proxmox:** Hypervisor cluster, node, and guest resource metrics (`prometheus-pve-exporter`)
- **UPS:** Power status, load, and battery telemetry (`prometheus-nut-exporter`)

## How It Works

1. **Edit in Grafana UI:** Create or update a dashboard directly in Grafana (panels, queries, tags, or layout).
2. **Automatic Branch & PR:** Saving changes through Git Sync commits the JSON definition to a new branch (`dashboard/YYYY-MM-DD-<id>`) and opens a pull request against `main`.
3. **CI Validation & Merge:** Repository checks run automatically on the pull request; once checks pass, changes are merged into `main`.
4. **Two-Way Sync:** Grafana tracks `main` as the source of truth, keeping the live instance aligned with the repository.
