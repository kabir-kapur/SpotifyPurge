from typing import Literal

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    app_name: str = "Spotify Purge Backend"
    app_env: Literal["development", "test", "production"] = "development"
    debug: bool = True

    api_prefix: str = "/api"
    frontend_base_url: str = "http://localhost:5173"

    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_database: str = "spotify_purge"

    spotify_client_id: str = ""
    spotify_client_secret: str = ""
    spotify_redirect_path: str = "/api/auth/callback"
    spotify_scopes: list[str] = [
        "user-library-read",
        "user-library-modify",
        "user-read-recently-played",
        "streaming",
        "user-read-email",
        "user-read-private",
    ]

    @computed_field
    @property
    def spotify_scope_string(self) -> str:
        return " ".join(self.spotify_scopes)


settings = Settings()
