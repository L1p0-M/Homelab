import os
from pathlib import Path as pathlibpath
from argparse import ArgumentParser
import hashlib
from shutil import move as movefile
import json
import subprocess
from dataclasses import dataclass, field
from typing import Any, Dict
from datetime import datetime
from jinja2 import Template
import yaml
import logging

log_level_env = os.environ.get('DEBUG', 'INFO').upper()
log_level = getattr(logging, log_level_env, logging.INFO)
logging.basicConfig(
    level=log_level,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("Post_Merge")


@dataclass()
class GithubOutputData:
    """Track generated-file changes and GitHub workflow metadata."""
    inventory_changed: bool = False
    readme_changed: bool = False
    hostvars_changed: bool = False
    pull_request_body: list[str] = field(default_factory=list)
    pull_request_title: str = "ops(ansible): Auto-Update Ansible Inventory"
    commit_message: str = "ops(ansible): Auto-Update Ansible Inventory"


class GithubWorkflow:
    """Create CI/CD change metadata and write it to the GitHub output file."""

    def __init__(self, dataclass):
        """Initialize the workflow handler with shared output data."""
        self.data = dataclass

    def write_to_github_output(self) -> bool:
        """Build the pull request details and publish them to GitHub Actions."""
        try:
            logger.debug(f"Inventory changed: {self.data.inventory_changed}, readmes changed: {self.data.readme_changed}, hostvars changed: {self.data.hostvars_changed}")
            if not self.generate_pr():
                return False

            github_output = os.getenv('GITHUB_OUTPUT')
            content = "\n".join(self.data.pull_request_body)
            if github_output:
                logger.info("Writing changes to github_output...")
                try:
                    with open(github_output, 'a') as f:
                        f.write(f"has_changes={self.data.inventory_changed or self.data.readme_changed or self.data.hostvars_changed}\n")
                        f.write(f"pr_title={self.data.pull_request_title}\n")
                        f.write(f"commit_message={self.data.commit_message}\n")
                        f.write("pr_body<<EOF\n")
                        f.write(f"{content}\n")
                        f.write("EOF\n")
                    return True

                except OSError as e:
                    logger.error(e)
                    return False
            return False

        except Exception as e:
            logger.error(f"{e}")
            return False

    def generate_pr(self) -> bool:
        """Generate the pull request title, commit message, and change summary."""
        logger.info("Generating PR Details...")

        self.data.pull_request_body = [
            "### Automated Infrastructure Documentation Update\n",
            "\nGitOps Pipeline successfully processed and updated based on the latest configuration changes.\n",
            "\n---",
            "#### Updated Components\n",
            f"- [{'x' if self.data.readme_changed else ' '}] `README.md` *(rendered Jinja2 infrastructure documentation)*",
            f"- [{'x' if self.data.inventory_changed else ' '}] `inventory.ini` *(created from terraform outputs)*",
            f"- [{'x' if self.data.hostvars_changed else ' '}] `ansible host_vars` *(created from docker stacks and jinja2 templates)*",
            "\n---",
            "> 🤖 *Generated automatically via CI/CD Pipeline. Please review and merge.*"
        ]
        logger.debug(self.data.pull_request_body)

        list_of_changes = {
            "README(s)": self.data.readme_changed,
            "Ansible Inventory": self.data.inventory_changed,
            "Ansible app-stacks": self.data.hostvars_changed

        }
        message = "chore: Auto-Update "
        parts = []
        for part_message, changed in list_of_changes.items():
            if changed:
                parts.append(part_message)

        message = message + " & ".join(str(m) for m in parts)
        logger.debug(f"Commit message: {message}")

        if not message:
            return False

        self.data.pull_request_title = message
        self.data.commit_message = self.data.pull_request_title
        return True


class AnsibleHostVars:
    """Generate and compare Ansible host variable files for discovered Docker hosts."""

    def __init__(self, stacks: dict = {}):
        """Initialize host variable generation for the provided stack metadata."""
        self.stacks = stacks
        self.workdir = os.environ.get("GITHUB_WORKSPACE") if os.environ.get("GITHUB_WORKSPACE", False) else os.getcwd()

    def generate(self) -> bool:
        """Write generated host variable files and replace changed destination files."""
        try:
            logger.info("Generating ansible host_vars files...")
            if not isinstance(self.stacks, dict) or self.stacks == {}:
                logger.warning("Cant generate ansible host_vars,because the stacks are empty! Exiting!")
                return False

            new_files = self.build_files()
            if new_files == []:
                raise RuntimeError("No host_vars files are generated!")

            count_of_changes = 0
            for new in new_files:
                old_file = str(pathlibpath(self.workdir).joinpath("ansible").joinpath("host_vars").joinpath(new.replace(".new", "")))
                if DiffCheck(old_file_path=old_file, new_file_path=new).check():
                    logger.info(f"{str(old_file)} is changed, replacing it with the new one...")
                    os.makedirs(name=pathlibpath(old_file).parent, exist_ok=True)
                    movefile(src=new, dst=old_file)
                    count_of_changes += 1
                    continue
                os.remove(new)

            return True if count_of_changes >= 1 else False

        except Exception as e:
            logger.error(f"Error while generating ansible host_vars: {e}")
            return False

        finally:
            if new_files and new_files != []:
                logger.info("Cleaning up host_vars files we dont need...")
                for file in new_files:
                    if os.path.exists(file):
                        os.remove(file)

    def build_files(self) -> list:
        """Render temporary YAML host variable files for each discovered host."""
        list_of_filenames = []
        for host, stacks in self.stacks.items():
            lines = [
                "# ===================================================#",
                "# AUTOMATICALLY GENERATED BY CI/CD                   #",
                "# DO NOT EDIT MANUALLY - CHANGES WILL BE OVERWRITTEN #",
                "# ===================================================#\n",
            ]

            if len(stacks.stacks) < 1 and len(stacks.templates) < 1:
                continue

            filename = f"{host.replace("_", "-")}.yml.new"
            lines.append("app_stacks:")

            for service in stacks.stacks:
                lines.append(f'  - "{service}"')

            if len(stacks.templates) > 0:
                lines.append("\napp_templates:")
                for template in stacks.templates:
                    lines.append(f'  - "{template}"')

            text = "\n".join(lines)
            logger.debug(text)

            try:
                with open(filename, "w") as f:
                    f.write(text)
                    f.write("\n")  # Needed to pass yaml linter :)
                list_of_filenames.append(filename)

            except OSError as e:
                logger.error(f"Error while writing to file: {e}")
                if os.path.exists(filename):
                    os.remove(path=filename)
                return []

        logger.info("New Ansible host_vars files are ready!")
        return list_of_filenames


@dataclass(frozen=True)
class Stacks:
    """Store Docker stack and Jinja2 template paths for one host."""
    host: str
    stacks: list[str] = field(default_factory=list)
    templates: list[str] = field(default_factory=list)


class DockerStacks:
    """Discover Docker Compose stacks and templates in the Ansible workspace."""

    def __init__(self):
        """Initialize the workspace and discovered stack registry."""
        self.workdir = os.environ.get("GITHUB_WORKSPACE") if os.environ.get("GITHUB_WORKSPACE", False) else os.getcwd()
        self.stacks = {}

    def find_stacks(self) -> dict:
        """Search the workspace and group stacks and templates by guest host."""
        logger.info("Searching for docker stacks and jinja2 templates...")
        stacks = {}
        for files in sorted(pathlibpath(self.workdir).rglob("docker-compose.*")):
            path_to_stack = str(pathlibpath(files).parent.relative_to(pathlibpath(self.workdir).joinpath("ansible"), walk_up=True))
            logger.debug(path_to_stack)
            guest = str(pathlibpath(str(path_to_stack).replace("../", "")).parts[1]).replace("_", "-")

            templates_pathes = []
            for template in sorted(pathlibpath(files).parent.rglob("**.j2")):
                templates_pathes.append(str(pathlibpath(template).relative_to(pathlibpath(self.workdir).joinpath("ansible"), walk_up=True)))

            logger.debug(templates_pathes)
            if guest in stacks and stacks[guest].get("stacks", None):
                stacks[guest]["stacks"].append(path_to_stack)
                if templates_pathes != [] and isinstance(stacks[guest].get("templates", None), list):
                    for temp in templates_pathes:
                        stacks[guest]["templates"].append(temp)
                continue

            stacks[guest] = {
                "stacks": [path_to_stack],
                "templates": templates_pathes
            }

        if stacks != {}:
            for guest, values in stacks.items():
                self.stacks[guest] = Stacks(host=guest, stacks=values.get("stacks", []), templates=values.get("templates", []))
            logger.debug(self.stacks)
            logger.info("Docker Stacks and jinja2 templates are found, continue with the generation...")
            return self.stacks

        logger.warning("Not found any stacks!")
        return {}


@dataclass(frozen=True)
class MetadataOutput:
    """Store metadata loaded from metadata.yaml files."""
    output: Dict[str, Any] = field(default_factory=dict)


class HostReadme:
    """Generate host README files from Terraform and metadata inputs."""

    def __init__(self, terraform_output: dict, docker_stacks: dict = {}):
        """Initialize README generation inputs, template, and shared helpers."""
        self.workdir = os.environ.get("GITHUB_WORKSPACE") if os.environ.get("GITHUB_WORKSPACE", False) else os.getcwd()
        self.terraform_output = terraform_output
        self.readme_template = self.get_readme_template()
        self.metadata = None
        self.terraform = Terraform()
        self.diffcheck = None
        self.dockerstacks = docker_stacks

    def generate(self) -> bool:
        """Render host READMEs and replace destination files that have changed."""
        try:
            logger.info("Generating readmes....")
            if not (isinstance(self.terraform_output.output, dict) and self.terraform_output.output != {}):
                raise RuntimeError("Terraform output is empty! Exiting")

            self.metadata = MetadataOutput(output=self.get_data_from_metadata())
            if not (isinstance(self.metadata.output, dict) and self.metadata.output != {}):
                logger.warning("Metadata output is empty! Genereting README without it!")

            readme_files = self.generate_readme()
            if readme_files == []:
                raise RuntimeError("No Readme files are generated! Exiting")

            changed = False
            for filename in readme_files:
                path_vars = filename.replace("_generated-README.md", "").split("--")
                node = path_vars[0]
                guestname = path_vars[1]
                if node and guestname:
                    old_path = pathlibpath(self.workdir).joinpath(pathlibpath(node)).joinpath(pathlibpath(guestname)).joinpath("README.md")
                    self.diffcheck = DiffCheck(old_file_path=str(old_path), new_file_path=str(filename))
                    if self.diffcheck.check():
                        logger.info(f"{str(old_path)} are changed! Replacing it with new one...")
                        os.makedirs(name=str(pathlibpath(old_path).parent), exist_ok=True)
                        movefile(src=str(filename), dst=str(old_path))
                        changed = True
                    else:
                        os.remove(path=str(filename))
            return changed

        except Exception as e:
            logger.error(f"An error occurred: {e}")
            return False

        finally:
            if readme_files != []:
                logger.info("Cleaning up generated readme files we dont need...")
                for files in readme_files:
                    if os.path.exists(str(files)):
                        os.remove(path=str(files))

    def get_data_from_metadata(self) -> dict:
        """Load metadata.yaml content and group it by host name."""
        metadatas = {}
        for files in sorted(pathlibpath(self.workdir).rglob("metadata.yaml")):
            logger.debug(f"Found metadata at: {files}")
            try:
                with open(files, 'r') as f:
                    yaml_data = yaml.load(f, Loader=yaml.FullLoader)

            except OSError as e:
                logger.error(e)
                continue

            if yaml_data:
                metadatas[str(pathlibpath(files).parent.name).replace("_", "-")] = yaml_data
        return metadatas

    def get_readme_template(self):
        """Locate and compile the Jinja2 README template."""
        template = sorted(pathlibpath(self.workdir).rglob("readme.template.j2"))[0]
        with open(str(template), 'r') as f:
            template_content = f.read()
            if not template_content:
                raise RuntimeError("Failed to read jinja2 template")
            logger.info("README Template is loaded!")
            return Template(template_content)

    def generate_readme(self) -> list:
        """Render one generated README file for each Terraform guest host."""
        try:
            tf_vars = self.terraform.process_output(output=self.terraform_output.output)
            metadata_vars = self.metadata.output

            new_files = []

            for node, guests in tf_vars.items():
                for guest in guests.values():
                    host = self.dockerstacks.get(guest.get("hostname").replace("_", "-"))
                    stacks_data = []
                    if host:
                        for docker_stacks in host.stacks:
                            stacks_data.append(str(pathlibpath(docker_stacks).parts[-1]))

                    data = {
                        "metadata": metadata_vars.get(guest.get("hostname"), {}),
                        "terraform": guest,
                        "node": node,
                        "docker": stacks_data
                    }

                    output = self.readme_template.render(
                        data=data,
                        generation_date=datetime.now().strftime("%Y-%m-%d")
                    )

                    filename = f'{node}--{guest.get("hostname").replace("-", "_")}_generated-README.md'
                    try:
                        with open(filename, 'w') as f:
                            f.write(output)
                            new_files.append(filename)

                    except OSError as e:
                        logger.error(e)
                        continue

            logger.info("README.md successfully generated!")
            return new_files

        except Exception as e:
            logger.error(f"Error while generating README.md: {e}")
            return []


class AnsibleInventory:
    """Generate and update the Ansible inventory from Terraform output."""

    def __init__(self, terraform_output: dict, inventory_path: str = "ansible/inventory.ini"):
        """Initialize inventory paths and Terraform/diff helper instances."""
        self.inventory_path = inventory_path
        self.terraform_output = terraform_output
        self.new_file = "./inventory.ini.new"
        self.terraform = Terraform()
        self.diffcheck = DiffCheck(old_file_path=self.inventory_path, new_file_path=self.new_file)

    def generate(self) -> bool:
        """Create the inventory, compare it with the existing file, and replace if changed."""
        try:
            logger.info("Generating Ansible Inventory...")
            if isinstance(self.terraform_output.output, dict) and self.terraform_output.output != {}:
                ansible_inv = self.generate_ansible_inventory(vars=self.terraform.process_output(output=self.terraform_output.output))
                if self.write_inventory_to_file(inventory_content=ansible_inv):
                    if self.diffcheck.check():
                        logger.info("Ansible Inventory is changed! Replacing it with the new one...")
                        movefile(src=self.new_file, dst=self.inventory_path)
                        return True

                    logger.info("No changes detected in Ansible Inventory")
                    return False

        except Exception as e:
            logger.error(f"An error occurred: {e}")
            return False

        finally:
            if os.path.exists("inventory.ini.new"):
                logger.info("Removing generated inventory file,because it matches the old one...")
                os.remove("inventory.ini.new")

    def generate_ansible_inventory(self, vars: dict) -> list:
        """Convert processed Terraform host data into Ansible inventory lines."""
        try:
            lines = [
                "# ===================================================#",
                "# AUTOMATICALLY GENERATED BY CI/CD                   #",
                "# DO NOT EDIT MANUALLY - CHANGES WILL BE OVERWRITTEN #",
                "# ===================================================#\n",
                "[all:children]",
            ]
            if not vars:
                return []

            for node in vars.keys():
                lines.append(f"NODE_{node}")

            ansible_groups = {}
            for node, guests in vars.items():
                lines.append(f"\n[NODE_{node}]")

                for guest_details in guests.values():
                    if isinstance(guest_details, dict) and guest_details.get("hostname", None) and guest_details.get("ip", None):
                        hostname = guest_details.get("hostname")
                        ip = guest_details.get("ip")
                        roles = guest_details.get("roles", [])
                        if "excluded" not in roles:
                            lines.append(f"{hostname} ansible_host={ip}")

                        for role in roles:
                            if role not in ansible_groups:
                                ansible_groups[role] = []
                            ansible_groups[role].append(f"{hostname} ansible_host={ip}")

            if ansible_groups != {}:
                for role_name, role_entries in ansible_groups.items():
                    lines.append(f"\n[{role_name}]")
                    lines.extend(sorted(role_entries))

            lines.append("\n[all:vars]")
            lines.append('ansible_user="{{ deploy_user }}"')

            lines.append("")
            content = "\n".join(lines)

            logger.info("Generating Ansible inventory file...")
            logger.debug(content)
            return content

        except Exception as e:
            logger.error(f"Error while creating inventory: {e}")
            return []

    def write_inventory_to_file(self, inventory_content: list) -> bool:
        """Write generated inventory content to a temporary output file."""
        try:
            if inventory_content == []:
                return False

            output_path = pathlibpath(self.new_file)

            with open(output_path, "w") as inventory_file:
                inventory_file.write(inventory_content)
            logger.info(f"Ansible inventory successfully written to {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error writing Ansible inventory to file: {e}")
            return False


@dataclass(frozen=True)
class TerraformOutput:
    """Store raw Terraform output grouped by module or workspace."""
    output: Dict[str, Any] = field(default_factory=dict)


class Terraform:
    """Discover Terraform workspaces and normalize their JSON outputs."""

    def __init__(self, terraform_path: str = "terraform", modules_path: str = "terraform/modules"):
        """Configure the Terraform search and excluded modules directories."""
        self.terraform_path = terraform_path
        self.modules_path = modules_path

    def process_output(self, output: dict) -> dict:
        """Extract host configuration values from Terraform module output records."""
        logger.info("Processing terraform outputs...")
        inventory_vars = {}
        for key, values in output.items():
            if not isinstance(values, dict) or "host_info" not in values:
                continue

            node_name = pathlibpath(key).name
            guest_config = values["host_info"]["value"]

            inventory_vars[node_name] = guest_config
        return inventory_vars

    def get_outputs(self) -> dict:
        """Initialize Terraform workspaces and collect their JSON outputs."""
        outputs = {}
        checked_dirs = []
        project_dir = os.getcwd()
        full_path = pathlibpath(project_dir).joinpath(self.modules_path)
        for files in sorted(pathlibpath(self.terraform_path).rglob("*.tf")):
            if full_path and pathlibpath(files).parent.is_relative_to(full_path):
                logger.debug(f"{files} Excluded")
                continue

            basedir = pathlibpath(files).parent

            if str(basedir) in checked_dirs:
                continue

            logger.info(f"Found *.tf file at: {basedir}")
            if not os.path.exists(basedir):
                checked_dirs.append(str(basedir))
                continue

            os.chdir(basedir)

            try:
                logger.info("Initializing terraform to be able to get the outputs...")
                subprocess.run(["terraform", "init"], shell=False, check=True)
                proc = subprocess.run(["terraform", "output", "-json"], shell=False, stdout=subprocess.PIPE, check=True)
            except subprocess.CalledProcessError:
                continue

            checked_dirs.append(str(basedir))

            cmd_output = json.loads(proc.stdout)
            if cmd_output and cmd_output != {}:
                outputs[str(basedir)] = cmd_output
            os.chdir(project_dir)

        return outputs


class DiffCheck:
    """Compare files by SHA-256 digest to detect content changes."""

    def __init__(self, old_file_path: str, new_file_path: str):
        """Initialize the existing and generated file paths to compare."""
        self.new_file_path = new_file_path
        self.old_file_path = old_file_path

    def check(self) -> bool:
        """Return whether the new file is missing, different, or newly introduced."""
        if not os.path.exists(self.old_file_path):
            return True
        try:
            with open(self.old_file_path, "rb") as e:
                exiting_digest = hashlib.file_digest(e, "sha256")
            with open(self.new_file_path, "rb") as n:
                new_digest = hashlib.file_digest(n, "sha256")
            return exiting_digest.hexdigest() != new_digest.hexdigest()

        except OSError as e:
            logger.error(f"Eror while comparing files with sha256: {e}")
            return False


class MasterClass:
    """Coordinate Terraform discovery and all generated infrastructure artifacts."""

    def __init__(self, output_path, search_path, modules_path):
        """Configure output and search paths and establish the workspace directory."""
        self.output_path = output_path
        self.search_path = search_path
        self.modules_path = modules_path
        self.workdir = os.environ.get("GITHUB_WORKSPACE") if os.environ.get("GITHUB_WORKSPACE", False) else os.getcwd()
        logger.info(f"Working directory: {self.workdir}")

    def start(self) -> bool:
        """Run inventory, README, host variable, and GitHub output generation."""
        try:
            terraform = Terraform(terraform_path=self.search_path, modules_path=self.modules_path)
            terraform_output = TerraformOutput(output=terraform.get_outputs())

            inventory = AnsibleInventory(inventory_path=self.output_path, terraform_output=terraform_output)
            os.chdir(self.workdir)  # Makeing sure we are at workdir for the initialization
            dockerstacks = DockerStacks()
            stacks = dockerstacks.find_stacks()
            readme = HostReadme(terraform_output=terraform_output, docker_stacks=stacks)
            ansiblehostvars = AnsibleHostVars(stacks=stacks)

            githubdata = GithubOutputData(inventory_changed=inventory.generate(), readme_changed=readme.generate(), hostvars_changed=ansiblehostvars.generate())
            githubworkflow = GithubWorkflow(dataclass=githubdata)
            return githubworkflow.write_to_github_output()

        except Exception as e:
            logger.error(e)
            return False


if __name__ == "__main__":
    arg_parser = ArgumentParser(description="Generate Ansible inventory+outputs.tf from Terraform files.")
    arg_parser.add_argument("--output", type=str, default="ansible/inventory.ini", help="Output path for the generated Ansible inventory file.")
    arg_parser.add_argument("--modules", type=str, default="terraform/modules/", help="The directory of your child modules, its going to be excluded while searching/generating")
    arg_parser.add_argument("--search", type=str, default="terraform/", help="Search path for Terraform files.")
    args = arg_parser.parse_args()
    main = MasterClass(output_path=args.output, search_path=args.search, modules_path=args.modules)
    if main.start():
        exit(0)
    exit(1)
