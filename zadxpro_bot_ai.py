import logging
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import google.generativeai as genai

# --- ТАНЗИМОТ ---
GEMINI_API_KEY = "AIzaSyBdsR0OZE3fkodIxhCanOIxkQb2mrS41a4"
TELEGRAM_TOKEN = "8350438089:AAHwlpkbzxbVAiMBTwUV8gSzMjewRy0lwms"
CHANNELS = ["@zadxproooo", "@zadxprootziv"] # Каналҳои ту

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher(bot)

# Функсия барои санҷиши обуна
async def check_sub(user_id):
    for channel in CHANNELS:
        member = await bot.get_chat_member(chat_id=channel, user_id=user_id)
        if member.status == 'left':
            return False
    return True

# Тугмаҳо барои обуна
def get_sub_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=1)
    btn1 = InlineKeyboardButton("Обуна ба канали 1", url="https://t.me/zadxproooo")
    btn2 = InlineKeyboardButton("Обуна ба канали 2", url="https://t.me/zadxprootziv")
    check_btn = InlineKeyboardButton("✅ Санҷиши обуна", callback_data="check_subscription")
    keyboard.add(btn1, btn2, check_btn)
    return keyboard

@dp.message_handler(commands=['start'])
async def start_cmd(message: types.Message):
    if await check_sub(message.from_user.id):
        await message.answer("Салом брат! Ту аллакай обуна ҳастӣ. Чӣ савол дорӣ?")
    else:
        await message.answer("Брат, барои истифодаи бот аввал ба каналҳои мо обуна шав:", reply_markup=get_sub_keyboard())

# Вақте ки тугмаи "Санҷиш"-ро пахш мекунад
@dp.callback_query_handler(text="check_subscription")
async def check_callback(call: types.CallbackQuery):
    if await check_sub(call.from_user.id):
        await call.message.delete() # Менюро нест мекунад
        await call.message.answer("Табрик! Обуна тасдиқ шуд. Ҳозир метавонӣ саволҳои худро нависӣ.")
    else:
        await call.answer("Ту ҳанӯз ба ҳамаи каналҳо обуна нашудаӣ! ❌", show_alert=True)

@dp.message_handler()
async def chat_ai(message: types.Message):
    if await check_sub(message.from_user.id):
        try:
            response = model.generate_content(message.text)
            await message.answer(response.text)
        except Exception as e:
            await message.answer(f"Хатогӣ: {e}")
    else:
        await message.answer("Брат, аввал обуна шав, баъд гап мезанем! 👇", reply_markup=get_sub_keyboard())

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)