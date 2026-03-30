"""Typed application settings loaded from environment and optional .env file."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.enums.app_environment import AppEnvironment


def _project_root() -> Path:
    """Resolve the repository root (MYPRODUCT) from this file location."""
    return Path(__file__).resolve().parent.parent.parent.parent


class Settings(BaseSettings):
    """
    All runtime configuration comes from environment variables or a root .env file.
    No secrets or connection details are hardcoded in source.
    """

    model_config = SettingsConfigDict(
        env_file=str(_project_root() / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    port: int = Field(default=5000, validation_alias="PORT")
    jwt_secret: str = Field(default="", validation_alias="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", validation_alias="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(
        default=60, validation_alias="JWT_ACCESS_TOKEN_EXPIRE_MINUTES"
    )

    mysql_host: str = Field(default="127.0.0.1", validation_alias="MYSQL_HOST")
    mysql_port: int = Field(default=3306, validation_alias="MYSQL_PORT")
    mysql_user: str = Field(default="", validation_alias="MYSQL_USER")
    mysql_password: str = Field(default="", validation_alias="MYSQL_PASSWORD")
    mysql_database: str = Field(default="", validation_alias="MYSQL_DATABASE")
    mysql_pool_min_size: int = Field(default=5, validation_alias="MYSQL_POOL_MIN_SIZE")
    mysql_pool_max_size: int = Field(default=20, validation_alias="MYSQL_POOL_MAX_SIZE")
    mysql_pool_recycle_seconds: int = Field(
        default=1800, validation_alias="MYSQL_POOL_RECYCLE_SECONDS"
    )

    mongodb_uri: str = Field(
        default="mongodb://127.0.0.1:27017", validation_alias="MONGODB_URI"
    )
    mongo_database: str = Field(default="", validation_alias="MONGO_DATABASE")
    mongo_max_pool_size: int = Field(default=50, validation_alias="MONGO_MAX_POOL_SIZE")
    mongo_min_pool_size: int = Field(default=5, validation_alias="MONGO_MIN_POOL_SIZE")

    redis_enabled: bool = Field(default=False, validation_alias="REDIS_ENABLED")
    redis_host: str = Field(default="127.0.0.1", validation_alias="REDIS_HOST")
    redis_port: int = Field(default=6379, validation_alias="REDIS_PORT")
    redis_db: int = Field(default=0, validation_alias="REDIS_DB")

    app_env: AppEnvironment = Field(
        default=AppEnvironment.DEVELOPMENT, validation_alias="APP_ENV"
    )
    cors_origins: str = Field(
        default="http://127.0.0.1:5173,http://localhost:5173",
        validation_alias="CORS_ORIGINS",
    )
    cors_origin_regex: str = Field(default="", validation_alias="CORS_ORIGIN_REGEX")

    api_prefix: str = Field(default="/api/v1", validation_alias="API_PREFIX")
    api_title: str = Field(default="MYPRODUCT API", validation_alias="API_TITLE")

    logs_dir_name: str = Field(default="logs", validation_alias="LOGS_DIR_NAME")
    api_log_file_name: str = Field(
        default="api.txt", validation_alias="API_LOG_FILE_NAME"
    )
    ui_log_file_name: str = Field(default="ui.txt", validation_alias="UI_LOG_FILE_NAME")

    enable_dev_token_endpoint: bool = Field(
        default=True, validation_alias="ENABLE_DEV_TOKEN_ENDPOINT"
    )

    @field_validator("redis_enabled", mode="before")
    @classmethod
    def coerce_redis_enabled(cls, value: object) -> bool:
        """Parse REDIS_ENABLED from env; unset/blank is off unless explicitly true."""
        if value is None or value == "":
            return False
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.strip().lower() in ("1", "true", "yes", "on")
        return bool(value)

    @field_validator("app_env", mode="before")
    @classmethod
    def coerce_app_env(cls, value: object) -> AppEnvironment | str:
        """Normalize APP_ENV string into AppEnvironment when possible."""
        if isinstance(value, AppEnvironment):
            return value
        if isinstance(value, str):
            lowered = value.strip().lower()
            for member in AppEnvironment:
                if member.value == lowered:
                    return member
        return value

    @property
    def project_root(self) -> Path:
        """Absolute path to the MYPRODUCT root directory."""
        return _project_root()

    @property
    def logs_dir(self) -> Path:
        """Directory where API and UI log files are stored (gitignored)."""
        return self.project_root / self.logs_dir_name

    @property
    def api_log_path(self) -> Path:
        """Full path to the API text log file."""
        return self.logs_dir / self.api_log_file_name

    @property
    def ui_log_path(self) -> Path:
        """Full path to the UI-ingested text log file."""
        return self.logs_dir / self.ui_log_file_name

    @property
    def mysql_configured(self) -> bool:
        """Whether MySQL credentials are present enough to open a pool."""
        return bool(self.mysql_user and self.mysql_database)

    @property
    def mongo_configured(self) -> bool:
        """Whether MongoDB database name is set."""
        return bool(self.mongo_database.strip())

    def cors_origin_list(self) -> list[str]:
        """Parse CORS_ORIGINS into a list of trimmed origins."""
        return [part.strip() for part in self.cors_origins.split(",") if part.strip()]

    def effective_cors_origin_regex(self) -> str | None:
        """
        Optional regex matched against the browser Origin header (in addition to CORS_ORIGINS).
        If CORS_ORIGIN_REGEX is unset and env is not production, allow common dev URLs:
        localhost / 127.0.0.1 / ::1 on any port, and 192.168.x.x (Vite --host / LAN).
        """
        if self.cors_origin_regex.strip():
            return self.cors_origin_regex.strip()
        if self.app_env == AppEnvironment.PRODUCTION:
            return None
        return (
            r"https?://(localhost|127\.0\.0\.1|\[::1\]|192\.168\.\d{1,3}\.\d{1,3})(:\d+)?$"
        )


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (singleton per process)."""
    return Settings()
