from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import Command
import asyncio
import logging
import sys
import os
from dotenv import load_dotenv

sys.path.append('.')
from model import check_toxic

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start_command(message: Message):
    """Обработка команды /start"""
    await message.answer(
        "Привет! Я проверяю сообщения на токсичность.\n"
        "Просто отправь мне текст, и я скажу, токсичный он или нет."
    )

@dp.message()
async def check_message(message: Message):
    """Проверка любого текстового сообщения"""
    if not message.text:
        await message.answer("Пожалуйста, отправьте текстовое сообщение")
        return
    
    try:
        result = check_toxic(message.text)
        
        if isinstance(result, dict):
            is_toxic = result['is_toxic']
            score = result.get('score', 0)
        else:
            is_toxic = result
            score = 0
        
        # Формируем ответ
        if is_toxic:
            response = f"🚫 Токсичное сообщение\n"
            if score > 0:
                response += f"Уверенность: {score:.2%}"
        else:
            response = f"✅ Нетоксичное сообщение\n"
            if score > 0:
                response += f"Уверенность: {1-score:.2%}"
        
        await message.answer(response)
        
    except Exception as e:
        logging.error(f"Ошибка: {e}")
        await message.answer("Произошла ошибка при проверке сообщения")

async def main():
    """Запуск бота"""
    print("🤖 Бот запускается...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())