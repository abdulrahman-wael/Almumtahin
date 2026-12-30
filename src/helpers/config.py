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

    GENERATION_BACKEND: str = "MISTRAL"
    EMBEDDING_BACKEND: str = "MISTRAL"

    GENERATION_MODEL_ID: str = "mistral-small-latest"
    EMBEDDING_MODEL_ID: str = "mistral-embed"
    EMBEDDING_MODEL_SIZE: int = 1024

    INPUT_DEFAULT_MAX_CHARACTERS: int = 1024
    GENERATION_DEFAULT_MAX_TOKENS: int = 200
    GENERATION_DEFAULT_TEMPERATURE: float = 0.1

    VECTORDB: str = 'QUDRANT'

    class Config:
        env_file = ".env"


def get_settings():
    return Settings()