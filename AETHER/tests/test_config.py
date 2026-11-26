
import tomllib

from aether.config.manager import (
    get_config_path,
    initialize_config,
    load_config,
)


def test_initialize_config(tmp_path, monkeypatch):
    monkeypatch.setenv(
        "AETHER_CONFIG_DIR",
        str(tmp_path)
    )

    path = initialize_config()

    assert path.exists()


def test_load_default_config(tmp_path, monkeypatch):
    monkeypatch.setenv(
        "AETHER_CONFIG_DIR",
        str(tmp_path)
    )

    initialize_config()

    config = load_config()

    assert config["company"]["max_agents"] == 10
    assert config["provider"]["name"] == "groq"


def test_config_is_valid_toml(tmp_path, monkeypatch):
    monkeypatch.setenv(
        "AETHER_CONFIG_DIR",
        str(tmp_path)
    )

    path = initialize_config()

    with path.open("rb") as file:
        config = tomllib.load(file)

    assert "company" in config
    assert "runtime" in config


def test_config_path(tmp_path, monkeypatch):
    monkeypatch.setenv(
        "AETHER_CONFIG_DIR",
        str(tmp_path)
    )

    assert get_config_path() == tmp_path / "aether.toml"
