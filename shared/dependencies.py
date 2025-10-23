# Заглушка для будущих зависимостей
from services.llm.deepseek_service import DeepSeekService

def get_deepseek_service() -> DeepSeekService:
    return DeepSeekService()