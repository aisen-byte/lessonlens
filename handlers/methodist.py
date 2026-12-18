from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from database import get_all_lessons

router = Router()

def get_methodist_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Все отчеты"), KeyboardButton(text="Аналитика центра")],
            [KeyboardButton(text="Сменить роль")]
        ],
        resize_keyboard=True
    )

@router.message(F.text == "Я Методист")
async def methodist_menu(message: Message):
    await message.answer("Панель методиста ЦЦОД «IT-Куб»:", reply_markup=get_methodist_kb())

@router.message(F.text == "Все отчеты")
async def all_reports(message: Message):
    lessons = await get_all_lessons()
    #забирает из бд список последних 10 уроков всех педагогов.
    #Каждый элемент lesson в этом списке - это кортеж из 7 значений по порядку: (id, teacher_name, score, wpm, paraziti_count, methodist_report, created_at).
    if not lessons:
        await message.answer("В базе пока нет ни одного разобранного урока.")
        return
        
    for lesson in lessons[:3]: #срез [:3] ограничивает вывод тремя последними отчётами, чтобы при нажатии кнопки 'все отчеты' бот не заспамил экран десятком длинных сообщений.
        l_id, t_name, score, wpm, paraziti, m_rep, date = lesson
        await message.answer(
            f"👨Педагог: {t_name} ({date[:16]})\n"
            f"Оценка: {score}/10, темп: {wpm} сл/мин, паразиты: {paraziti}\n\n"
            f"{m_rep}"
        )

@router.message(F.text == "Аналитика центра")
async def center_analytics(message: Message):
    lessons = await get_all_lessons()
    if not lessons:
        await message.answer("Недостаточно данных для аналитики.")
        return
        
    total = len(lessons)
    avg_score = round(sum(l[2] for l in lessons) / total, 1)
    avg_wpm = int(sum(l[3] for l in lessons) / total)
    avg_paraziti = round(sum(l[4] for l in lessons) / total, 1)
    
    await message.answer(
        f"Сводная аналитика по центру:\n\n"
        f"Всего проверено уроков: {total}\n"
        f"Средняя оценка качества: {avg_score} / 10\n"
        f"Средний темп речи: {avg_wpm} слов/мин\n"
        f"Среднее число слов-паразитов: {avg_paraziti}"
    )