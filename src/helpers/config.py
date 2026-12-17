from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str
    APP_VERSION: str

    MISTRAL_API_KEY: str

    FILE_ASSET_ALLOWED_TYPES: list
    FILE_ASSET_MAX_SIZE: int

    FILE_ASSET_DEFAULT_CHUNK_SIZE: int

    MONGODB_URL: str
    MONGODB_ASYNCDATABASE: str

    class Config:
        env_file = '.env'

def get_settings():
    return Settings()