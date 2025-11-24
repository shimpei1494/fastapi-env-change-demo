# settings_env.py
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class EnvSettings(BaseSettings):
    app_name: str = "DefaultEnvApp"
    feature_flag: bool = False

    model_config = SettingsConfigDict(
        env_prefix="DEMO_",
        env_file=".env.local",
        env_file_encoding="utf-8",
    )


@lru_cache
def get_env_settings() -> EnvSettings:
    return EnvSettings()
