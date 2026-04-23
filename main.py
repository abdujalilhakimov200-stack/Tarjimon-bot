import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from deep_translator import GoogleTranslator
from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "Bot ishlashda davom etmoqda!"

def run_flask():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(f"Salom, {message.from_user.first_name}!\nMen tayyorman, matn yuboring.")

@dp.message(F.text)
async def translate_text(message: types.Message):
    await bot.send_chat_action(message.chat.id, "typing")
    try:
        translated = GoogleTranslator(source='auto', target='uz').translate(message.text)
        await message.reply(translated)
    except Exception:
        await message.answer("Xatolik yuz berdi.")

async def main():
   
    Thread(target=run_flask).start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

