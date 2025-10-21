import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.client.bot import DefaultBotProperties
from dotenv import load_dotenv
import google.generativeai as genai

# Завантажуємо токени
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Ініціалізація бота (aiogram 3.7+)
bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode="HTML")
)
dp = Dispatcher()

# Налаштування Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

with open("context.txt", "r", encoding="utf-8") as f:
    global_context = f.read().strip()

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Привіт! Я бот з підтримкою Gemini 🤖\n. Я твій домашній ментор. "
                         "Мені згодували System instructions і я готовий тобі допомагати.\n "
                         "Запитай мене через команду 'ментор'")

@dp.message(Command("ментор"))
async def hi_command(message: types.Message):
    # Беремо текст після команди /hi
    user_text = message.text.replace("/hi", "").strip()
    if not user_text:
        user_text = "Привіт!"

    # Формуємо запит до Gemini: контекст + повідомлення користувача
    prompt = f"{global_context}\nКористувач: {user_text}\nБот:"

    try:
        # Виклик Gemini асинхронно
        response = await asyncio.to_thread(model.generate_content, prompt)
        await message.answer(response.text, parse_mode=None)  # parse_mode=None, без HTML
    except Exception as e:
        await message.answer(f"⚠️ Помилка при запиті до Gemini:\n{e}")

async def main():
    print("🤖 Bot started. Listening for updates...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
