import os
import subprocess
import logging
from sys import exit

log_level_env = os.environ.get('DEBUG', 'INFO').upper()
log_level = getattr(logging, log_level_env, logging.INFO)
logging.basicConfig(
    level=log_level,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("Bootstrap")



def check_env() -> bool:
    required_vars = ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "SOPS_AGE_KEY", "ANSIBLE_VAULT_PASSWORD", "ANSIBLE_DEPLOY_SSH_KEY", "ANSIBLE_SOPS_AGE_KEY", "ANSIBLE_CONFIG"]
    pass

def load_env() -> bool:
    if not os.path.exists(".env"):
        logger.warning(".env file not found. Skipping environment variable loading.")
        return False
    logger.info("Loading environment variables from .env file...")
    try:
        with open(".env") as f:
            for line in f:
                if line.strip() and not line.startswith("#"):
                    key, value = line.strip().split("=", 1)
                    os.environ[key] = value
        logger.info("Environment variables loaded successfully.")
        return True
    except Exception as e:
        logger.error(f"Failed to load .env file: {e}")
        return False

if __name__ == "__main__":
    logger.info("Starting bootstrap process...")
    if not load_env():
        logger.warning("Failed to load environment variables. Proceeding with existing environment.")
    if not check_env():
        logger.error("Environment check failed. Exiting.")
        exit(1)
    
