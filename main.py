import os
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import yaml

app = FastAPI()

# Allow browser access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Defaults ----------
config = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000",
}

# ---------- YAML ----------
with open("config.development.yaml") as f:
    config.update(yaml.safe_load(f))

# ---------- .env ----------
load_dotenv()

env_map = {
    "APP_PORT": "port",
    "NUM_WORKERS": "workers",   # alias
    "APP_DEBUG": "debug",
    "APP_LOG_LEVEL": "log_level",
    "APP_API_KEY": "api_key",
}

for env_key, cfg_key in env_map.items():
    value = os.getenv(env_key)
    if value is not None:
        config[cfg_key] = value

# ---------- OS ENV ----------
# Environment variables already override .env because os.environ
# contains them after load_dotenv unless overridden by the OS.
for env_key, cfg_key in env_map.items():
    if env_key in os.environ:
        config[cfg_key] = os.environ[env_key]


def to_bool(v):
    if isinstance(v, bool):
        return v
    return str(v).lower() in ("true", "1", "yes", "on")


@app.get("/effective-config")
def effective_config(set: list[str] | None = Query(default=[])):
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

    # Never expose the secret
    result["api_key"] = "****"

    return result