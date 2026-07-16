from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator

class Env(BaseSettings):
    API_PREFIX  : str
    SECRET_KEY  : str
    ALGORITHM   : str
    DB_HOST     : str
    DB_PORT     : str
    DB_NAME     : str
    DB_USER     : str
    DB_PASSWORD : str
    ACCESS_TOKEN_EXPIRE_MINUTES : int
    ENVIRONMENT : str
    ALLOWED_ORIGINS : list[str]
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_SERVER: str
    MAIL_PORT: int
    FRONTEND_URL: str
    APP_URL: str
    
    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_origins(cls, value):
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",")]
        return value
    
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

env = Env()