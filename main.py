import os
import yaml
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Load .env WITHOUT overriding OS variables
# -----------------------------
load_dotenv(override=False)

# -----------------------------
# Defaults
# -----------------------------
config = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000",
}

# -----------------------------
# YAML
# -----------------------------
with open("config.development.yaml", "r") as f:
    yaml_config = yaml.safe_load(f)
    if yaml_config:
        config.update(yaml_config)

# -----------------------------
# Environment (.env or OS)
# OS values automatically win because
# load_dotenv(override=False) does not
# overwrite existing OS environment vars.
# -----------------------------
env_map = {
    "APP_PORT": "port",
    "NUM_WORKERS": "workers",      # alias
    "APP_DEBUG": "debug",
    "APP_LOG_LEVEL": "log_level",
    "APP_API_KEY": "api_key",
}

for env_key, cfg_key in env_map.items():
    value = os.getenv(env_key)
    if value is not None:
        config[cfg_key] = value


def to_bool(value):
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in (
        "true",
        "1",
        "yes",
        "on",
    )


@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):
    result = config.copy()

    # CLI overrides
    for item in set:
        if "=" not in item:
            continue
        key, value = item.split("=", 1)
        result[key] = value

    # Type coercion
    result["port"] = int(result["port"])
    result["workers"] = int(result["workers"])
    result["debug"] = to_bool(result["debug"])
    result["log_level"] = str(result["log_level"])

    # Mask secret
    result["api_key"] = "****"

    return result