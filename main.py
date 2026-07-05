from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import dotenv_values
import yaml
import os

app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def to_bool(v):
    return str(v).lower() in ["true", "1", "yes", "on"]

def coerce(key, value):
    if key in ["port", "workers"]:
        return int(value)
    if key == "debug":
        return to_bool(value)
    return str(value)

@app.get("/effective-config")
def effective_config(set: list[str] = []):
    config = {
        "port": 8000,
        "workers": 1,
        "debug": False,
        "log_level": "info",
        "api_key": "default-secret-000",
    }

    # YAML layer
    with open("config.development.yaml") as f:
        config.update(yaml.safe_load(f))

    # .env layer
    envfile = dotenv_values(".env")

    mapping = {
        "APP_PORT": "port",
        "APP_DEBUG": "debug",
        "APP_API_KEY": "api_key",
        "NUM_WORKERS": "workers",
    }

    for k, v in envfile.items():
        if k in mapping:
            config[mapping[k]] = coerce(mapping[k], v)

    # OS env layer
    os_mapping = {
        "APP_PORT": "port",
        "APP_WORKERS": "workers",
        "APP_DEBUG": "debug",
        "APP_LOG_LEVEL": "log_level",
        "APP_API_KEY": "api_key",
    }

    for env_key, cfg_key in os_mapping.items():
        if env_key in os.environ:
            config[cfg_key] = coerce(cfg_key, os.environ[env_key])

    # CLI overrides
    for item in set:
        if "=" in item:
            k, v = item.split("=", 1)
            config[k] = coerce(k, v)

    config["api_key"] = "****"

    return config
