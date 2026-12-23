"""Environment-based configuration for TechAssist AI."""

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    techassist_env: str = Field(default="development")
    techassist_log_level: str = Field(default="INFO")
    qdrant_url: str = Field(default="http://localhost:6333")
    qdrant_collection_prefix: str = Field(default="techassist")
    datasets_cache_dir: str = Field(default=".cache/datasets")
    manifests_dir: str = Field(default="data/manifests")
    hf_token: SecretStr | None = Field(default=None)
    freellmapi_base_url: str | None = Field(default=None)
    freellmapi_api_key: SecretStr | None = Field(default=None)
    ollama_host: str = Field(default="http://localhost:11434")
    techassist_api_key: SecretStr | None = Field(default=None)
    techassist_rate_limit_rpm: int = Field(default=30, ge=0)
    techassist_max_request_bytes: int = Field(default=32768, ge=1024)
    techassist_response_cache_enabled: bool = Field(default=True)
    techassist_response_cache_ttl_s: int = Field(default=3600, ge=0)
    techassist_response_cache_max_entries: int = Field(default=256, ge=1)
    techassist_max_daily_cost_usd: float = Field(default=0.0, ge=0.0)
    techassist_max_daily_voyage_tokens: int = Field(default=50000, ge=0)

    def redacted_dict(self) -> dict[str, str | bool | None]:
        """Return configuration dictionary with secret fields redacted."""
        return {
            "techassist_env": self.techassist_env,
            "techassist_log_level": self.techassist_log_level,
            "qdrant_url": self.qdrant_url,
            "qdrant_collection_prefix": self.qdrant_collection_prefix,
            "datasets_cache_dir": self.datasets_cache_dir,
            "manifests_dir": self.manifests_dir,
            "hf_token": "***REDACTED***" if self.hf_token is not None else None,
            "freellmapi_base_url": self.freellmapi_base_url,
            "freellmapi_api_key": (
                "***REDACTED***" if self.freellmapi_api_key is not None else None
            ),
            "ollama_host": self.ollama_host,
            "techassist_api_key": (
                "***REDACTED***" if self.techassist_api_key is not None else None
            ),
            "techassist_rate_limit_rpm": str(self.techassist_rate_limit_rpm),
            "techassist_max_request_bytes": str(self.techassist_max_request_bytes),
            "techassist_response_cache_enabled": self.techassist_response_cache_enabled,
            "techassist_response_cache_ttl_s": str(self.techassist_response_cache_ttl_s),
            "techassist_max_daily_cost_usd": str(self.techassist_max_daily_cost_usd),
            "techassist_max_daily_voyage_tokens": str(self.techassist_max_daily_voyage_tokens),
        }


def get_settings() -> Settings:
    """Instantiate application settings from the active environment."""
    return Settings()
