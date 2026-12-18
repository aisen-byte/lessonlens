import aiosqlite #бдшник асинхронный

baza = "lessons.db"

async def init_db():
    async with aiosqlite.connect(baza) as db:
        #9 таблица lessons
        #11 нумерует новые уроки
        #21 дата и время на момент добавления записи в бд
        await db.execute("""
            CREATE TABLE IF NOT EXISTS lessons(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                teacher_id INTEGER,
                teacher_name TEXT,
                duration_sec REAL,
                wpm INTEGER,
                paraziti_count INTEGER,
                score INTEGER,
                teacher_report TEXT,
                methodist_report TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def save_lesson(teacher_id, teacher_name, duration, wpm, paraziti, score, t_rep, m_rep):
    async with aiosqlite.connect(baza) as db:
        #31 добавляет новую строку в таблицу
        #32 а это заполнители, ну именно "?"
        await db.execute("""
            INSERT INTO lessons (teacher_id, teacher_name, duration_sec, wpm, paraziti_count, score, teacher_report, methodist_report)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (teacher_id, teacher_name, duration, wpm, paraziti, score, t_rep, m_rep))
        await db.commit()

async def get_teacher_lessons(teacher_id):
    async with aiosqlite.connect(baza) as db:
        cursor = await db.execute(
            "SELECT id, score, wpm, paraziti_count, teacher_report, created_at FROM lessons WHERE teacher_id = ? ORDER BY id DESC LIMIT 5",
            #DESC LIMIT 5 - сортировка по убыванию и ограничение до 5 последних записей, а этт где id берет только id автора,
            #соответстветствующий id пользователя в телеграмме, который нажал кнопку мои отчеты ну и в итоге мы получаем только его записи
            (teacher_id,)
        )
        return await cursor.fetchall() #забирает все найденные строки из курсора в виде обычного списка кортежей питона

async def get_all_lessons():
    async with aiosqlite.connect(baza) as db:
        cursor = await db.execute(
            "SELECT id, teacher_name, score, wpm, paraziti_count, methodist_report, created_at FROM lessons ORDER BY id DESC LIMIT 10"
            #DESC LIMIT 10 - сортировка по убыванию и ограничение до 10 последних записей
        )
        return await cursor.fetchall()