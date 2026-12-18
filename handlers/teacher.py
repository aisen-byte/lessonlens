import os
from aiogram import Router, F, Bot
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

from services.stt import transcribe
from services.analyzer import analyze_speech_metrics, generate_reports
from database import save_lesson, get_teacher_lessons

router = Router()
#9 и 12 строки создают ветку обработчиков для педагога и функцию клавиатуры, где каждый внутренний список
#[] отвечает за один ряд кнопок внизу чата.
def get_teacher_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Загрузить урок")],
            [KeyboardButton(text="Мои уроки"), KeyboardButton(text="Помощь")],
            [KeyboardButton(text="Сменить роль")]
        ],
        resize_keyboard=True
    )

@router.message(F.text == "Я Преподаватель")
async def teacher_menu(message: Message):
    await message.answer("Вы вошли как Преподаватель. Выберите действие:", reply_markup=get_teacher_kb())

@router.message(F.text == "Загрузить урок")
async def ask_audio(message: Message):
    await message.answer("Отправьте голосовое сообщение или аудиофайл (MP3/WAV/OGG) с записью урока.")

@router.message(F.text == "Помощь")
async def teacher_help(message: Message):
    await message.answer(
        "Как получить разбор урока:\n"
        "1) Запишите фрагмент занятия на диктофон или прямо в Telegram.\n"
        "2) Отправьте аудио в этот чат.\n"
        "3) Подождите 10-20 секунд - бот оценит структуру урока, темп речи и слова-паразиты."
    )

@router.message(F.text == "Мои уроки")
async def my_lessons(message: Message): #вытаскивает из lessons.db последние 5 уроков именно этого пользователя.
    lessons = await get_teacher_lessons(message.from_user.id)
    if not lessons:
        await message.answer("У вас пока нет проверенных уроков. Отправьте первую аудиозапись")
        return
    
    for lesson in lessons:
        l_id, score, wpm, paraziti, t_rep, date = lesson #распаковывает кортеж из базы в 6 отдельных переменных, а date[:16] обрезает дату
        await message.answer(
            f"Дата: {date[:16]}, оценка: {score}/10\n"
            f"Темп: {wpm} сл/мин, паразитов: {paraziti}\n\n"
            f"{t_rep}"
        )

@router.message(F.voice | F.audio)
async def handle_audio(message: Message, bot: Bot):
    status_msg = await message.answer("Скачиваю аудио и запускаю распознавание речи...") #отправляет индикатор,
    #чтобы пользователь видел, что бот не завис, а работает
    file_obj = message.voice if message.voice else message.audio
    if file_obj.file_size > 20 * 1024 * 1024:
        await status_msg.edit_text("⚠️ Файл слишком большой (лимит Telegram Bot API — 20 МБ). Загрузите фрагмент урока до 15 минут.")
        return


    os.makedirs("temp", exist_ok=True)
    file_id = message.voice.file_id if message.voice else message.audio.file_id #достаёт id файла независимо от того,
    #записано ли это голосовое прямо в тг или прикреплен готовый аудиофайл
    file_path = f"temp/{file_id}.ogg"
    
    try:
        file = await bot.get_file(file_id)
        await bot.download_file(file.file_path, file_path) #сохраняет звук во временную папку temp/
        
        text, duration = transcribe(file_path)
        if not text:
            await status_msg.edit_text("Не удалось распознать речь. Попробуйте записать звук громче.")
            return
            
        await status_msg.edit_text("Анализирую структуру урока и речь...") #отправляет обновление статуса
        wpm, total_paraziti, found_paraziti = analyze_speech_metrics(text, duration)
        score, t_rep, m_rep = await generate_reports(text, wpm, total_paraziti, found_paraziti)

        # сохраняет результаты в базу данных
        await save_lesson(
            teacher_id=message.from_user.id,
            teacher_name=message.from_user.full_name,
            duration=duration,
            wpm=wpm,
            paraziti=total_paraziti,
            score=score,
            t_rep=t_rep,
            m_rep=m_rep
        )

        await status_msg.delete()
        await message.answer(
            f"Разбор завершён. Итоговая оценка: {score}/10\n"
            f"Темп речи: {wpm} сл/мин, слов-паразитов: {total_paraziti}\n\n"
            f"{t_rep}"
        )
    except Exception as e:
        print(f"Ошибка при обработке аудио: {e}")
        await status_msg.edit_text(f"Произошла ошибка при обработке")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)