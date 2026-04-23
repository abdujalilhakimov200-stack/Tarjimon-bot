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

user_data = {}

LANGS = {
    'Uzbek': 'uz', 'Russian': 'ru', 'Korean': 'ko', 'Chinese': 'zh-CN',
    'English': 'en', 'German': 'de', 'French': 'fr', 'Spanish': 'es',
    'Turkish': 'tr', 'Arabic': 'ar', 'Kazakh': 'kk', 'Tajik': 'tg',
    'Kyrgyz': 'ky', 'Italian': 'it'
}

MESSAGES = {
    'en': {'start': "Welcome! Please choose the bot interface language:", 'choose': "Choose language", 'src': "Choose source language:", 'dest': "Choose target language:", 'error': "Sorry, I can't translate this word or sentence 🥲"},
    'uz': {'start': "Xush kelibsiz! Bot interfeysi tilini tanlang:", 'choose': "Tilni tanlash", 'src': "Qaysi tildan:", 'dest': "Qaysi tilga:", 'error': "Kechirasiz, men bu so'z yoki gapni tarjima qila olmayman 🥲"},
    'ru': {'start': "Добро пожаловать! Выберите язык интерфейса бота:", 'choose': "Выбрать язык", 'src': "С какого языка:", 'dest': "На какой язык:", 'error': "Извините, я не могу перевести это слово или предложение 🥲"}
}

def get_ui_lang_kb():
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="setui_uz"))
    builder.row(types.InlineKeyboardButton(text="🇬🇧 English", callback_data="setui_en"))
    builder.row(types.InlineKeyboardButton(text="🇷🇺 Русский", callback_data="setui_ru"))
    return builder.as_markup()

def get_lang_selection_kb(prefix):
    builder = InlineKeyboardBuilder()
    for name, code in LANGS.items():
        builder.add(types.InlineKeyboardButton(text=name, callback_data=f"{prefix}_{code}"))
    builder.adjust(2)
    return builder.as_markup()

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(MESSAGES['en']['start'], reply_markup=get_ui_lang_kb())

@dp.callback_query(F.data.startswith("setui_"))
async def set_ui_lang(callback: types.CallbackQuery):
    ui_lang = callback.data.split('_')[1]
    user_data[callback.from_user.id] = {'ui_lang': ui_lang, 'src': None, 'dest': None}
    
    kb = types.ReplyKeyboardMarkup(
        keyboard=[[types.KeyboardButton(text=MESSAGES[ui_lang]['choose'])]],
        resize_keyboard=True
    )
    await callback.message.answer(f"✅ Language set!", reply_markup=kb)
    await callback.answer()

@dp.message(F.text.in_([MESSAGES['en']['choose'], MESSAGES['uz']['choose'], MESSAGES['ru']['choose']]))
async def start_lang_setup(message: types.Message):
    ui = user_data.get(message.from_user.id, {'ui_lang': 'en'})['ui_lang']
    await message.answer(MESSAGES[ui]['src'], reply_markup=get_lang_selection_kb("src"))

@dp.callback_query(F.data.startswith("src_"))
async def set_src(callback: types.CallbackQuery):
    src_code = callback.data.split('_')[1]
    user_data[callback.from_user.id]['src'] = src_code
    ui = user_data[callback.from_user.id]['ui_lang']
    await callback.message.edit_text(MESSAGES[ui]['dest'], reply_markup=get_lang_selection_kb("dest"))
    await callback.answer()

@dp.callback_query(F.data.startswith("dest_"))
async def set_dest(callback: types.CallbackQuery):
    dest_code = callback.data.split('_')[1]
    user_data[callback.from_user.id]['dest'] = dest_code
    ui = user_data[callback.from_user.id]['ui_lang']
    await callback.message.edit_text("✅ Ready! Send your text.")
    await callback.answer()

@dp.message(F.text)
async def translate(message: types.Message):
    user = user_data.get(message.from_user.id)
    if not user or not user['dest']:
        ui = user.get('ui_lang', 'en') if user else 'en'
        await message.answer(MESSAGES[ui]['choose'], reply_markup=get_ui_lang_kb())
        return

    try:
        translated = GoogleTranslator(source=user['src'] or 'auto', target=user['dest']).translate(message.text)
        if not translated: raise Exception
        await message.reply(translated)
    except:
        await message.reply(MESSAGES[user['ui_lang']]['error'])

async def main():
    Thread(target=run_flask).start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
