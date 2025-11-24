# country_settings.py
from enum import Enum
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class Country(str, Enum):
    AMERICA = "america"
    JAPAN = "japan"
    FRANCE = "france"


class CountryEnvSettings(BaseSettings):
    country_name: Country = Country.JAPAN

    model_config = SettingsConfigDict(
        env_file=".env.local",
        env_file_encoding="utf-8",
        extra="ignore",  # 他の設定クラスの環境変数を無視
    )


class BusinessHours(BaseModel):
    """営業時間"""
    start: str
    end: str
    timezone: str


class LocaleConfig(BaseModel):
    """地域設定"""
    timezone: str
    date_format: str
    number_format: str


class ContactInfo(BaseModel):
    """連絡先情報"""
    support_email: str
    phone: str
    business_hours: BusinessHours


class BetaFeatures(BaseModel):
    """ベータ機能フラグ"""
    new_dashboard: bool
    ai_chat: bool


class FeatureLimits(BaseModel):
    """機能制限"""
    max_upload_size_mb: int
    max_requests_per_minute: int


class Features(BaseModel):
    """機能設定"""
    payment_methods: list[str]
    beta_features: BetaFeatures
    limits: FeatureLimits


class CountryConfig(BaseModel):
    """国別設定"""
    country: str
    language: str
    currency: str
    greeting: str
    locale: LocaleConfig
    contact: ContactInfo
    features: Features


@lru_cache
def get_country_env_settings() -> CountryEnvSettings:
    """環境変数から国設定を取得"""
    return CountryEnvSettings()


@lru_cache
def _load_country_config(country: Country) -> CountryConfig:
    """指定された国のYAML設定をロード"""
    yaml_path = Path(f"config_{country.value}.yaml")
    
    if not yaml_path.exists():
        raise FileNotFoundError(
            f"Config file not found: {yaml_path}. "
            f"Please create config_{country.value}.yaml"
        )
    
    data = yaml.safe_load(yaml_path.read_text(encoding="utf-8")) or {}
    return CountryConfig(**data)


def get_country_config(
    env_settings: CountryEnvSettings,
) -> CountryConfig:
    """環境変数に基づいて適切な国設定を取得"""
    return _load_country_config(env_settings.country_name)
