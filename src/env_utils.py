from pathlib import Path
from dotenv import load_dotenv
import json
import os

LOADED = False

def find_project_root(start: Path, marker: str = ".azure") -> Path:
    current = start.resolve()
    for parent in [current] + list(current.parents):
        if (parent / marker).exists():
            return parent
    raise FileNotFoundError(f"Could not find project root containing '{marker}'")

def load_azdenv():
    # Start from the current file
    here = Path(__file__).parent

    # Find project root
    project_root = find_project_root(here)

    load_dotenv(dotenv_path=project_root / "local/.env", override=True)

    azure_dir = project_root / ".azure"
    
    # find all subdirectories under .azure
    subdirs = [p for p in azure_dir.iterdir() if p.is_dir()]

    if not subdirs:
        raise FileNotFoundError(f"No subfolders found under {azure_dir}")
    if len(subdirs) > 1:
        raise RuntimeError(f"Expected exactly one subfolder under {azure_dir}, found: {subdirs}")

    env_folder = subdirs[0]
    env_path = env_folder / ".env"

    print(f"Using environment file: {env_path}")

    load_dotenv(dotenv_path=env_path, override=True)
    print(f"Succesfully loaded env from '{env_path}'.\n")
    LOADED = True

def get_deployment_name():
    if not LOADED:
        load_azdenv()
    
    deployments = json.loads(os.getenv("AZURE_AI_DEPLOYMENTS"))
    # print(deployments)          # ['o4-mini']
    deployment_name = deployments[0]
    return deployment_name

def get_openai_services_url():
    if not LOADED:
        load_azdenv()
    
    return "https://" + os.getenv("AZURE_AI_ACCOUNT_NAME") + ".services.ai.azure.com/openai/v1"
