import os
from dotenv import load_dotenv

load_dotenv()

# Load the environment (e.g., loc, dev, prod, test, uat)
ENV: str = os.getenv("ENV", "dev").lower()

# Define a prefix based on the environment
ENV_PREFIX = ENV.upper()  # e.g., 'LOC', 'DEV', 'PROD', 'TEST', 'UAT'

# Helper to fetch environment-specific values
def get_env_var(key: str, default=None):
    return os.getenv(f"{ENV_PREFIX}_{key}", default)

# common variables
PORT: int = int(os.getenv("PORT", 8000))
RELOAD: bool = os.getenv("RELOAD", "true").lower() in ("true", "1", "yes")

# Use environment-specific variables
MONGO_URI: str = get_env_var("MONGO_URI")
DB_NAME: str = get_env_var("DB_NAME")
