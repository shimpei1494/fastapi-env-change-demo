# settings_yaml.py
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel


class YamlSettings(BaseModel):
    app_name: str = "DefaultYamlApp"
    feature_flag: bool = False


@lru_cache
def get_yaml_settings() -> YamlSettings:
    path = Path("settings.yaml")

    if path.exists():
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return YamlSettings(**data)

    return YamlSettings()
