# main.py
from functools import lru_cache

from fastapi import Depends, FastAPI

from country_settings import (
    CountryConfig,
    CountryEnvSettings,
    get_country_config,
    get_country_env_settings,
)
from settings_env import EnvSettings, get_env_settings
from settings_yaml import YamlSettings, get_yaml_settings

app = FastAPI()


@app.get("/env-demo")
def env_demo(settings: EnvSettings = Depends(get_env_settings)):
    return {
        "source": "env",
        "app_name": settings.app_name,
        "feature_flag": settings.feature_flag,
    }


@app.get("/yaml-demo")
def yaml_demo(settings: YamlSettings = Depends(get_yaml_settings)):
    return {
        "source": "yaml",
        "app_name": settings.app_name,
        "feature_flag": settings.feature_flag,
    }


@lru_cache
def get_country_config_dependency() -> CountryConfig:
    """依存性注入用: 環境変数に基づいた国設定を取得（起動時に1回だけ読み込み）"""
    env_settings = get_country_env_settings()
    return get_country_config(env_settings)


@app.get("/country-demo")
def country_demo(
    config: CountryConfig = Depends(get_country_config_dependency),
):
    env_settings = get_country_env_settings()
    return {
        "source": "country_yaml",
        "selected_country": env_settings.country_name.value,
        "country": config.country,
        "language": config.language,
        "currency": config.currency,
        "greeting": config.greeting,
        "locale": {
            "timezone": config.locale.timezone,
            "date_format": config.locale.date_format,
        },
        "contact": {
            "support_email": config.contact.support_email,
            "business_hours": {
                "start": config.contact.business_hours.start,
                "end": config.contact.business_hours.end,
            },
        },
        "features": {
            "payment_methods": config.features.payment_methods,
            "beta_features": {
                "new_dashboard": config.features.beta_features.new_dashboard,
                "ai_chat": config.features.beta_features.ai_chat,
            },
            "max_upload_size_mb": config.features.limits.max_upload_size_mb,
        },
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
