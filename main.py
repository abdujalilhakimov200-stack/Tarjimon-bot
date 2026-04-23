import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from deep_translator import GoogleTranslator
from flask import Flask
from threading import Thread

app = Flask('')
@app.route('/')
def home(): return "Bot ishlashda davom etmoqda!"

def run_flask():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
bot = Bot(token=TOKEN)
dp = Dispatcher()

user_modes = {}

def get_lang_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="🇺🇿 UZ -> 🇬🇧 EN", callback_data="uz_en"))
    builder.row(types.InlineKeyboardButton(text="🇬🇧 EN -> 🇺🇿 UZ", callback_data="en_uz"))
    builder.row(types.InlineKeyboardButton(text="🇷🇺 RU -> 🇺🇿 UZ", callback_data="ru_uz"))
    builder.row(types.InlineKeyboardButton(text="🇺🇿 UZ -> 🇷🇺 RU", callback_data="uz_ru"))
    builder.row(types.InlineKeyboardButton(text="🇩🇪 DE -> 🇺🇿 UZ", callback_data="de_uz"))
    builder.row(types.InlineKeyboardButton(text="🇹🇷 TR -> 🇺🇿 UZ", callback_data="tr_uz"))
    builder.row(types.InlineKeyboardButton(text="🇰🇷 KO -> 🇺🇿 UZ", callback_data="ko_uz"))
    builder.row(types.InlineKeyboardButton(text="🇪🇸 ES -> 🇺🇿 UZ", callback_data="es_uz"))
    return builder.as_markup()

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "🌍 Global Tarjimon Botga xush kelibsiz!\n\nIltimos, tarjima yo'nalishini tanlang:",
        reply_markup=get_lang_keyboard()
    )

@dp.callback_query()
async def process_callback(callback_query: types.CallbackQuery):
    mode = callback_query.data
    user_modes[callback_query.from_user.id] = mode
    
    langs = {
        "uz_en": "O'zbekcha -> Inglizcha",
        "en_uz": "Inglizcha -> O'zbekcha",
        "ru_uz": "Ruscha -> O'zbekcha",
        "uz_ru": "O'zbekcha -> Ruscha",
        "de_uz": "Nemischa -> O'zbekcha",
        "tr_uz": "Turkcha -> O'zbekcha",
        "ko_uz": "Koreyscha -> O'zbekcha",
        "es_uz": "Ispancha -> O'zbekcha"
    }
    
    await callback_query.answer()
    await callback_query.message.edit_text(
        f"✅ Yo'nalish tanlandi: **{langs[mode]}**\n\nEndi matn yuboring, men uni tarjima qilaman.",
        parse_mode="Markdown"
    )

@dp.message(F.text)
async def translate_text(message: types.Message):
    user_id = message.from_user.id
    if user_id not in user_modes:
        await message.answer("Iltimos, avval tarjima yo'nalishini tanlang:", reply_markup=get_lang_keyboard())
        return

    mode = user_modes[user_id]
    src, dest = mode.split('_')
    
    await bot.send_chat_action(message.chat.id, "typing")
    try:
        translated = GoogleTranslator(source=src, target=dest).translate(message.text)
        await message.reply(f"🎯 **Tarjima:**\n\n{translated}", parse_mode="Markdown")
    except Exception:
        await message.answer("⚠️ Tarjima qilishda xatolik. Matnni tekshiring.")

async def main():
    Thread(target=run_flask).start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
