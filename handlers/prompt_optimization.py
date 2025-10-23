from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from services.llm.deepseek_service import DeepSeekService

router = Router()
deepseek_service = DeepSeekService()

@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "🚀 **Prompt Optimizer Bot**\n\n"
        "Я помогу улучшить ваши промты для нейросетей!\n\n"
        "Просто отправьте мне ваш промт, и я:\n"
        "• 🔍 Проанализирую его качество\n"
        "• ✨ Улучшу структуру и ясность\n"
        "• 💰 Подскажу как сэкономить токены\n\n"
        "Отправьте ваш промт для начала оптимизации!"
    )

@router.message(Command("optimize"))
async def cmd_optimize(message: Message, state: FSMContext):
    await message.answer(
        "Отлично! Отправьте ваш промт, и я его оптимизирую.\n\n"
        "Пример хорошего промта:\n"
        "<i>\"Напиши код на Python для парсинга веб-страницы\"</i>\n\n"
        "Пример улучшенной версии:\n"
        "<i>\"Ты Senior Python Developer. Напиши код на Python для парсинга заголовков с веб-страницы. Используй библиотеки requests и BeautifulSoup. Добавь обработку ошибок и таймауты. Верни полный рабочий код.\"</i>"
    )

@router.message(F.text & ~F.text.startswith('/'))
async def handle_prompt_optimization(message: Message):
    user_prompt = message.text.strip()

    if len(user_prompt) > 4000:
        await message.answer("❌ Промт слишком длинный. Максимальная длина - 4000 символов.")
        return

    if len(user_prompt) < 10:
        await message.answer("❌ Промт слишком короткий. Минимальная длина - 10 символов.")
        return

    processing_msg = await message.answer("🔄 Анализирую и оптимизирую ваш промт...")

    try:
        # Анализ качества
        analysis_result = await deepseek_service.analyze_prompt_quality(user_prompt)

        # Оптимизация
        optimization_result = await deepseek_service.optimize_prompt(user_prompt)

        if not optimization_result["success"]:
            await processing_msg.edit_text("❌ Ошибка при оптимизации промта. Попробуйте позже.")
            return

        optimized_prompt_text = optimization_result['optimized_prompt']

        # ✅ Сообщение 1: Уведомление о завершении
        await processing_msg.edit_text("✅ **Оптимизация завершена!**")

        # ✅ Сообщение 2: ЧИСТЫЙ промт (без лишнего текста) для легкого копирования
        # Отправляем промт как отдельное сообщение с моноширинным шрифтом
        await message.answer(
            f"<code>{optimized_prompt_text}</code>",
            parse_mode="HTML"
        )

        # ✅ Сообщение 3: Инструкция по копированию и рекомендации
        tips_text = (
            "💡 **Чтобы скопировать промт:**\n"
            "1. Нажмите на сообщение с промтом выше\n"
            "2. Нажмите \"Копировать текст\"\n"
            "3. Вставьте в любую LLM (ChatGPT, Claude, DeepSeek и др.)\n\n"

            "🎯 **Рекомендации по выбору LLM:**\n"
            "• GPT-4 → Сложные задачи, аналитика\n"
            "• Claude → Длинные тексты, креатив\n"
            "• DeepSeek → Программирование, код\n"
            "• Gemini → Быстрые ответы\n\n"

            "🔄 **Хотите улучшить другой промт?** Просто отправьте его!"
        )

        await message.answer(tips_text)

    except Exception as e:
        await processing_msg.edit_text(f"❌ Произошла ошибка: {str(e)}")