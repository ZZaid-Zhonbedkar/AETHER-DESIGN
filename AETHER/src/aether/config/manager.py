
import os
import tomllib

from pathlib import Path

from aether.config.defaults import DEFAULT_CONFIG


def get_config_dir() -> Path:
    custom = os.getenv("AETHER_CONFIG_DIR")

    if custom:
        return Path(custom).expanduser()

    base = os.getenv("XDG_CONFIG_HOME")

    if base:
        return Path(base).expanduser() / "aether"

    return Path.home() / ".config" / "aether"


def get_config_path() -> Path:
    return get_config_dir() / "aether.toml"


def initialize_config(force: bool = False) -> Path:
    config_dir = get_config_dir()
    config_dir.mkdir(parents=True, exist_ok=True)

    config_path = get_config_path()

    if config_path.exists() and not force:
        return config_path

    config_path.write_text(DEFAULT_CONFIG, encoding="utf-8")

    return config_path


def load_config() -> dict:
    config_path = get_config_path()

    if not config_path.exists():
        initialize_config()

    with config_path.open("rb") as file:
        config = tomllib.load(file)

    company = config.get("company", {})
    provider = config.get("provider", {})
    runtime = config.get("runtime", {})

    if not company.get("name"):
        raise ValueError("Company name cannot be empty.")

    max_agents = company.get("max_agents", 10)

    if not isinstance(max_agents, int) or isinstance(max_agents, bool):
        raise ValueError("max_agents must be an integer.")

    if not 1 <= max_agents <= 10:
        raise ValueError("max_agents must be between 1 and 10.")

    concurrency = runtime.get("max_concurrent_agents", 3)

    if not isinstance(concurrency, int) or isinstance(concurrency, bool):
        raise ValueError("max_concurrent_agents must be an integer.")

    if not 1 <= concurrency <= max_agents:
        raise ValueError(
            "Concurrency must be between 1 and max_agents."
        )

    provider["name"] = os.getenv(
        "AETHER_PROVIDER",
        provider.get("name", "groq"),
    )

    return config
