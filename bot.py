import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

from config import bot_token
from database import init_db
from handlers import teacher, methodist

logging.basicConfig(level=logging.INFO)

bot = Bot(token=bot_token)
dp = Dispatcher()

dp.include_router(teacher.router)
dp.include_router(methodist.router)

def get_role_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Я Преподаватель")],
            [KeyboardButton(text="Я Методист")]
        ],
        resize_keyboard=True
    )

@dp.message(CommandStart())
@dp.message(F.text == "Сменить роль")
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я ИИ-помощник для разбора уроков ЦЦОД «IT-Куб».\n\n"
        "Выберите вашу роль в меню ниже:",
        reply_markup=get_role_kb()
    )

async def main():
    await init_db()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())