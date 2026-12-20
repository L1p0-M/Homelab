import os
import subprocess
import logging
import json
import sys
import time
import venv
import platform


log_level_env = os.environ.get('DEBUG', 'INFO').upper()
log_level = getattr(logging, log_level_env, logging.INFO)
logging.basicConfig(
    level=log_level,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("Bootstrap")
nas = False
reverse_proxy = False


class Venv:
    def __init__(self, packages: list = [], venv_dir: str = ".venv"):
        '''Manage python venv, create, install deps, switch to it'''
        if packages == []:
            logger.info("No packages to install in venv...Continue without installing anything")
        self.packages = packages
        self.venv_dir = venv_dir
        self.is_a_venv = False
        self.python_path = os.path.join(self.venv_dir, "bin", "python")

    def setup(self) -> bool:
        '''Setup the whole Venv, create it, install deps, switch to it'''
        self.is_a_venv = self.is_venv()
        if self.is_a_venv:
            logger.info("Running inside a Venv! Continue without creating one!")
            if self.install_deps():
                logger.info("Dependency installation successfull")
                return True
            return False
        else:
            if self.create_venv():
                logger.info("Venv created! Restarting using it!")
                if self.switch_to_venv():
                    return True
            return False

    def is_venv(self) -> bool:
        '''Check if we are running inside a venv'''
        logger.info("Checking environment...")
        return (hasattr(sys, "real_prefix") or (hasattr(sys, "base_prefix") and sys.base_prefix != sys.prefix))

    def create_venv(self) -> bool:
        '''Create the venv'''
        if not os.path.exists(self.venv_dir):
            logger.info("Creating Venv...")
            venv.EnvBuilder(with_pip=True).create(self.venv_dir)
            return True

        logger.warning("Venv dir already exists!")
        return True

    def install_deps(self) -> bool:
        '''Install pip dependencies'''
        try:
            if self.is_a_venv and self.packages != []:
                subprocess.run([self.python_path, "-m", "pip", "install", *self.packages], check=True)
            return True

        except subprocess.CalledProcessError as e:
            logger.error(f"Error while installing dependencies in venv: {e}")
            return False

    def switch_to_venv(self) -> bool:
        '''Switch to the created venv'''
        try:
            os.execle(self.python_path, self.python_path, __file__, os.environ)
            return True

        except Exception as e:
            logger.error(f"Failed to switch to Venv: {e}")
            return False


def go_to_repo_root() -> bool:
    '''Go to the root of the repository.'''
    try:
        repo_root = subprocess.check_output(["git", "rev-parse", "--show-toplevel"]).decode().strip()
        os.chdir(repo_root)
        logger.info(f"Changed working directory to repository root: {repo_root}")
        return True

    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to change directory to repository root: {e}")
        return False


def install_dependencies() -> bool:
    '''Install required dependencies'''
    logger.info("Installing required dependencies...")
    try:
        if not os.path.exists("ansible") or not os.path.isdir("ansible"):
            logger.error("Ansible directory not found.")
            return False

        ansible_dependencies = os.path.join(os.getcwd(), "ansible", "requirements.yml")
        distro = platform.freedesktop_os_release()
        logger.info(f"Detected distribution: {distro.get('NAME', 'Unknown')}")
        logger.debug(f"Distro infos: {distro}")

        if not distro.get('ID', None):
            logger.error("Could not determine the Linux distribution ID. Exiting.")
            return False

        if distro.get('ID') in ['ubuntu', 'debian']:
            logger.info("Installing dependencies for Debian/Ubuntu...")
            subprocess.run(["sudo", "apt", "update", "-y"], check=True)
            subprocess.run(["sudo", "apt", "install", "-y", "curl", "wget", "age", "ansible"], check=True)

            subprocess.run(["sudo", "mkdir", "-p", "/usr/share/keyrings"], check=True)
            if not os.path.exists("/usr/share/keyrings/hashicorp-archive-keyring.gpg"):
                get_key_cmd = "wget -O - https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg"
                subprocess.run(get_key_cmd, shell=True, check=True)

            arch = subprocess.check_output(["dpkg", "--print-architecture"]).decode().strip()
            if not os.path.exists("/etc/apt/sources.list.d/hashicorp.list"):
                os_codename = distro.get('VERSION_CODENAME', 'trixie')
                repo_line = f"deb [arch={arch} signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com {os_codename} main"
                subprocess.run(f"echo '{repo_line}' | sudo tee /etc/apt/sources.list.d/hashicorp.list", shell=True, check=True)
                subprocess.run(["sudo", "apt", "update", "-y"], check=True)

            subprocess.run(["sudo", "apt", "install", "-y", "terraform"], check=True)

            if not os.path.exists("/usr/local/bin/sops"):
                subprocess.run(["curl", "-LO", f"https://github.com/getsops/sops/releases/download/v3.13.3/sops-v3.13.3.linux.{arch}"], check=True)
                subprocess.run(["sudo", "mv", f"sops-v3.13.3.linux.{arch}", "/usr/local/bin/sops"], check=True)
                subprocess.run(["sudo", "chmod", "+x", "/usr/local/bin/sops"], check=True)

        elif distro.get('ID') in ['arch']:
            logger.info("Installing dependencies for Arch Linux...")
            subprocess.run(["sudo", "pacman", "-Sy", "--noconfirm", "terraform", "ansible", "sops", "age"], check=True)

        else:
            raise NotImplementedError(f"{distro.get('NAME', 'Unknown')} is not implemented yet...")

        logger.info(subprocess.check_output(["ansible", "--version"]).decode().strip())
        logger.info(subprocess.check_output(["terraform", "version"]).decode().strip())
        logger.info(subprocess.check_output(["sops", "--version"]).decode().strip())

        subprocess.run(["ansible-galaxy", "collection", "install", "-r", ansible_dependencies], check=True)
        logger.info("Dependencies installed successfully.")
        return True

    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install dependencies: {e}")
        return False


def run_infrastructure_bootstrap() -> bool:
    '''Run the infrastructure bootstrap using Terraform.'''
    logger.info("Running infrastructure bootstrap...")
    if not os.path.exists("terraform") or not os.path.isdir("terraform"):
        logger.error("Terraform directory not found.")
        return False

    try:
        global nas
        global reverse_proxy

        for dirs in os.listdir("terraform"):
            # Skip TrueNAS and the Reverse Proxy config,because we need the VMs first!
            if dirs.lower().startswith("truenas"):
                nas = dirs
                continue

            if dirs.lower().startswith("npm"):
                reverse_proxy = dirs
                continue

            if dirs.startswith("modules"):
                continue

            dir_path = os.path.join("terraform", dirs)
            if os.path.exists(dir_path) and os.path.isdir(dir_path):
                if run_terraform(dir_path):
                    continue
                raise RuntimeError(f"Error while initializing/applying terraform for {dirs}")

        if nas:
            api_key = str(input("Please setup your NAS VM and copy your api key here(or press enter for the default one):"))
            if api_key not in ["", None]:
                os.environ["TF_VAR_truenas_api_key"] = api_key

            nas_dir = os.path.join("terraform", nas)
            if os.path.exists(nas_dir) and os.path.isdir(nas_dir):
                if not run_terraform(nas_dir):
                    raise RuntimeError(f"Error while initializing/applying terraform for {dirs}")

    except Exception as e:
        logger.error(f"Terraform bootstrap failed: {e}")
        return False

    logger.info("Terraform bootstrap completed successfully.")
    return True


def setup_reverse_proxy() -> bool:
    '''Setup reverse proxy entrys with terraform'''
    try:
        logger.info("Setting up Reverse Proxy entrys...")
        if not go_to_repo_root():
            raise RuntimeError("Unable to change directory to repo root")

        if not reverse_proxy:
            logger.warning("No Reverse Proxy config found! Skipping setup...")
            return True

        user = str(input("Reverse Proxy Username(press enter if you are using the one in secrets):"))
        password = str(input("Reverse Proxy Password(press enter if you are using the one in secrets):"))
        if user not in ["", None]:
            os.environ["TF_VAR_npm_username"] = user
        if password not in ["", None]:
            os.environ["TF_VAR_npm_password"] = password

        proxy_path = os.path.join("terraform", reverse_proxy)
        if os.path.exists(proxy_path) and os.path.isdir(proxy_path):
            if run_terraform(proxy_path):
                return True
        return False

    except Exception as e:
        logger.error(f"Error while setting up Reverse Proxy entrys: {e}")
        return False


def run_terraform(dir) -> bool:
    '''Initialize Terraform in a directory and apply it'''
    try:
        if os.path.isdir(dir):
            logger.info(f"Bootstrapping Terraform in directory: {dir}")
            subprocess.run(["terraform", "init"], cwd=dir, check=True)
            subprocess.run(["terraform", "apply", "-auto-approve"], cwd=dir, check=True)

    except subprocess.CalledProcessError as e:
        logger.error(f"Terraform bootstrap failed: {e}")
        return False
    return True


def get_ips_from_terraform() -> dict:
    '''Retrieve IPs from Terraform outputs.'''
    logger.info("Retrieving IPs from Terraform outputs...")
    ips = {}
    try:
        for dirs in os.listdir("terraform"):
            if dirs.startswith("modules"):
                continue

            dir_path = os.path.join("terraform", dirs)
            if not os.path.isdir(dir_path):
                logger.warning(f"Skipping non-directory Terraform path: {dir_path}")
                continue

            logger.info(f"Retrieving outputs from Terraform directory: {dir_path}")
            output = subprocess.check_output(["terraform", "output", "-json"], cwd=dir_path)
            vms_outputs = output.decode().strip()
            logger.debug(f"Terraform outputs for {dirs}: {vms_outputs}")
            json_output = json.loads(vms_outputs)

            if json_output == {}:
                logger.warning(f"No outputs found in Terraform directory: {dir_path}")
                continue

            if "host_info" in json_output and "value" in json_output["host_info"]:
                for name in json_output["host_info"]["value"]:
                    if "ip" in json_output["host_info"]["value"][name]:
                        ips[name] = json_output["host_info"]["value"][name]["ip"]
                    logger.debug(f"Retrieved IP for {name}: {json_output['host_info']['value'][name]['ip']}")

        logger.info(f"Retrieved IPs for hosts: {ips}")

    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to retrieve Terraform outputs: {e}")
        return {}

    logger.info("Successfully retrieved IPs from Terraform outputs.")
    return ips


def wait_until_ready(ips: dict) -> bool:
    '''Wait until all Guests are available by pinging their IPs.'''
    logger.info("Waiting for all Guests to be available...")
    for name, ip in ips.items():
        logger.info(f"Checking availability of Guest: '{name}' at IP: '{ip}'...")
        checked_times = 0
        while True:
            try:
                if checked_times >= 24:  # 2 mins of waiting to be online
                    logger.warning(f"Guest '{name} is not available after 2mins of waiting...Skipping it")
                    break

                response = subprocess.run(
                    ["ping", "-c", "1", "-W", "1", ip],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                if response.returncode == 0:
                    logger.info(f"Guest '{name}' is available.")
                    break
                else:
                    logger.warning(f"Guest '{name}' is not available yet. Retrying...")

            except Exception as e:
                logger.error(f"Error while checking Guest '{name}': {e}")
                return False

            checked_times += 1
            time.sleep(5)
    logger.info("All Guests are available.")
    return True


def run_site_playbook() -> bool:
    '''Run the Ansible site playbook to configure the Guests.'''
    logger.info("Running Ansible site playbook...")
    if not os.path.exists("ansible") or not os.path.isdir("ansible"):
        logger.error("Ansible directory not found. Exiting.")
        return False

    os.chdir("ansible")
    logger.info("Changed working directory to 'ansible' for playbook execution.")

    if not os.path.exists("site.yml"):
        logger.error("Ansible playbook 'site.yml' not found in 'ansible' directory. Exiting.")
        return False

    try:
        if not os.path.exists("id_rsa"):
            logger.info("SSH private key 'id_rsa' not found in 'ansible' directory. Making sure it exists.")
            with open("id_rsa", "w") as key_file:
                key_file.write(f"{os.environ.get('ANSIBLE_DEPLOY_SSH_KEY', '')}\n")
            os.chmod("id_rsa", 0o600)
            logger.info("SSH private key 'id_rsa' created and permissions set.")

        subprocess.run(["ansible-playbook", "site.yml", "--key-file", "./id_rsa"], check=True)
        logger.info("Ansible site playbook executed successfully.(See output above for details.)")
        os.remove("id_rsa")
        logger.info("Temporary SSH private key 'id_rsa' removed after playbook execution.")
        return True

    except subprocess.CalledProcessError as e:
        logger.error(f"Ansible playbook execution failed: {e}")
        return False

    finally:
        if os.path.exists("id_rsa"):
            os.remove("id_rsa")


def check_env() -> bool:
    '''Check if all required environment variables are set.'''
    required_vars = [
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
        "SOPS_AGE_KEY",
        "ANSIBLE_VAULT_PASSWORD",
        "ANSIBLE_DEPLOY_SSH_KEY",
        "ANSIBLE_SOPS_AGE_KEY",
        "ANSIBLE_CONFIG"
    ]
    for var in required_vars:
        if var not in os.environ:
            logger.error(f"Required environment variable '{var}' is missing.")
            return False
    logger.info("All required environment variables are set.")
    return True


def load_env() -> bool:
    '''Load environment variables from .env file if it exists.'''
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if not os.path.exists(".env"):
        logger.warning(".env file not found. Skipping environment variable loading.")
        return False

    logger.info("Loading environment variables from .env file...")
    try:
        if not load_dotenv(".env"):
            logger.warning("No environment variables were loaded from .env file.")
            return False

        logger.info("Environment variables loaded successfully.")
        return True

    except Exception as e:
        logger.error(f"Failed to load .env file: {e}")
        return False


if __name__ == "__main__":
    logger.info("Starting bootstrap process...")
    try:
        venvclass = Venv(packages=["python-dotenv==1.2.4"], venv_dir=".venv")
        if not venvclass.setup():
            logger.error("Failed to Create virtual environment/install dependencies. Exiting.")
            sys.exit(1)

        # Lazy load dotenv library after switched/created VENV and made sure is installed!
        from dotenv import load_dotenv
        if not load_env():
            logger.warning("Failed to load environment variables. Proceeding with existing environment.")

        if not check_env():
            logger.error("Environment check failed. Exiting.")
            sys.exit(1)

        if not go_to_repo_root():
            logger.error("Failed to change to repository root. Exiting.")
            sys.exit(1)

        if not install_dependencies():
            logger.error("Dependency installation failed. Exiting.")
            sys.exit(1)

        if not run_infrastructure_bootstrap():
            logger.error("Infrastructure bootstrap failed. Exiting.")
            sys.exit(1)

        ips = get_ips_from_terraform()
        if not ips:
            logger.error("Failed to retrieve IPs from Terraform outputs. Exiting.")
            sys.exit(1)

        logger.info("Infrastructure bootstrap completed successfully.")
        if not wait_until_ready(ips):
            logger.error("Something went wrong while checking the availability of the Guests. Exiting.")
            sys.exit(1)

        logger.info("Starting Ansible playbook execution...")
        if not run_site_playbook():
            logger.error("Ansible playbook execution failed. Exiting.")
            sys.exit(1)

        input("Please setup your reverse proxy login, then press enter!")
        if not setup_reverse_proxy():
            logger.error("Reverse Proxy setup failed. Exiting.")
            sys.exit(1)

        logger.info("Bootstrap process completed successfully.")
        sys.exit(0)

    except (RuntimeError, NotImplementedError) as e:
        logger.error(e)
        sys.exit(1)

    except KeyboardInterrupt:
        logger.warning("Interrupted by user.")
        sys.exit(0)
