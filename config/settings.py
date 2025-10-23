import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # Telegram Bot
    BOT_TOKEN: str = os.getenv("BOT_TOKEN")

    # Deepseek API
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_API_URL: str = "https://api.deepseek.com/v1/chat/completions"

    # Database (пока не используем, но закладываем)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./bot.db")

    # Redis (пока не используем, но закладываем)
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")

    # Bot settings
    MAX_PROMPT_LENGTH: int = 4000
    OPTIMIZATION_TIMEOUT: int = 30

    class Config:
        env_file = ".env"

settings = Settings()