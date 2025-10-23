import httpx
import json
from typing import Optional, Dict, Any
from config.settings import settings

class DeepSeekService:
    def __init__(self):
        self.api_key = settings.DEEPSEEK_API_KEY
        self.api_url = settings.DEEPSEEK_API_URL
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

    async def optimize_prompt(self, user_prompt: str) -> Dict[str, Any]:
        """
        Основная функция оптимизации промта через Deepseek
        """
        system_message = """Ты эксперт по оптимизации промтов для LLM. 
        Пользователь присылает сырой промт - ты должен его улучшить по следующим критериям:

        1. ЧЕТКОСТЬ - сделать формулировки ясными и однозначными
        2. СТРУКТУРА - организовать информацию логическими блоками  
        3. КОНКРЕТНОСТЬ - заменить общие фразы на конкретные требования
        4. КОНТЕКСТ - добавить недостающую информацию для лучшего понимания
        5. ФОРМАТ - указать желаемый формат ответа если нужно

        Верни ТОЛЬКО улучшенную версию промта, без лишних объяснений.
        """

        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": f"Оптимизируй этот промт:\n\n{user_prompt}"}
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()

                data = response.json()
                optimized_prompt = data["choices"][0]["message"]["content"]

                return {
                    "success": True,
                    "optimized_prompt": optimized_prompt.strip(),
                    "tokens_used": data.get("usage", {}).get("total_tokens", 0)
                }

            except httpx.HTTPError as e:
                return {
                    "success": False,
                    "error": f"HTTP error: {str(e)}",
                    "optimized_prompt": None
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": f"Unexpected error: {str(e)}",
                    "optimized_prompt": None
                }

    async def analyze_prompt_quality(self, prompt: str) -> Dict[str, Any]:
        """
        Анализ качества промта (Health Score)
        """
        analysis_prompt = f"""Проанализируй этот промт и оцени его по 10-балльной шкале:
        
        Промт: {prompt}
        
        Верни ответ в формате JSON:
        {{
            "clarity_score": 0-10,
            "specificity_score": 0-10, 
            "structure_score": 0-10,
            "overall_score": 0-10,
            "main_weaknesses": ["список слабых мест"],
            "improvement_suggestions": ["список предложений по улучшению"]
        }}
        """

        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "user", "content": analysis_prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 1000
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()

                data = response.json()
                analysis_text = data["choices"][0]["message"]["content"]

                # Парсим JSON ответ (в реальности нужно более надежное парсинг)
                try:
                    analysis_data = json.loads(analysis_text)
                    return {
                        "success": True,
                        "analysis": analysis_data
                    }
                except json.JSONDecodeError:
                    return {
                        "success": False,
                        "error": "Failed to parse analysis response",
                        "analysis": None
                    }

            except Exception as e:
                return {
                    "success": False,
                    "error": f"Analysis failed: {str(e)}",
                    "analysis": None
                }
