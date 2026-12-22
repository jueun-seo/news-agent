from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    DB_URL: str
    ANTHROPIC_API_KEY: str
    DISCORD_WEBHOOK_URL: str = ''

settings = Settings()