"""The app's settings. In Docker, Compose passes them in; on your laptop they come from .env.
A real environment variable wins over .env, and .env wins over the defaults below."""

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)

    # Ollama runs on your laptop, outside Docker.
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "qwen3.5:4b"

    # The names-db server, and one key per door.
    names_db_url: str = "http://localhost:8200"
    write_key: SecretStr
    read_key: SecretStr
