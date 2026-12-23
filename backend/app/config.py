from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://openlingo:openlingo@localhost:5432/openlingo_db"
    app_name: str = "OpenLingo School API"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
