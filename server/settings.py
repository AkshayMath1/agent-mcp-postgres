"""The server's settings. Docker Compose passes them in as environment variables."""

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class ServerSettings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore", hide_input_in_errors=True)

    # The server's own login: it may read and add rows, nothing more.
    database_url: SecretStr
    write_key: SecretStr
    read_key: SecretStr
    port: int = 8200
