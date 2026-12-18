import re #шаблоны для поиска слов-паразитов
from gigachat import GigaChat
from config import api_token, paraziti

def analyze_speech_metrics(text:str, dlina_sec: float):
    words=re.findall(r'\w+', text.lower())
    total_words=len(words)
    minutes=max(dlina_sec / 60.0, 0.1)
    wpm=int(total_words/minutes) #если что это количество слов в минуту

    text_lower = text.lower()
    found_paraziti = {}
    total_paraziti = 0
    
    for word in paraziti:
        matches = re.findall(rf'\b{word}\b', text_lower) #чтобы ну не находило в словах типа "нуля", "нумерация" и т.д.
        count = len(matches)
        if count > 0:
            found_paraziti[word] = count
            total_paraziti += count
            
    return wpm, total_paraziti, found_paraziti

async def generate_reports(text: str, wpm: int, total_paraziti: int, found_paraziti: dict):
    prompt = f"""
    Ты методист образовательного центра IT-Куб. Проанализируй расшифровку урока.
    Метрики речи: темп {wpm} слов/мин, слов-паразитов: {total_paraziti} ({found_paraziti}).
    Текст урока: "{text}"

    Верни ответ строго в таком формате с разделителем ===:
    ОЦЕНКА: [число от 1 до 10]
    ===
    [Отчёт для ПЕДАГОГА: похвала, проверка этапов (приветствие, цель, объяснение, вопросы, итоги), разбор речи и 3 совета. Используй эмодзи.]
    ===
    [Отчёт для МЕТОДИСТА: официальная сводка по чек-листу этапов с цитатами из текста и рекомендации по контролю.]
    """
# эт промпт

    async with GigaChat(credentials=api_token, verify_ssl_certs=False) as giga:
        models_info = await giga.aget_models()
        available_model = models_info.data[0].id_
        response = await giga.achat({"model": available_model, "messages": [{"role": "user", "content": prompt}]})



    raw = response.choices[0].message.content #чистый овтет
    parts = raw.split("===") #разделятор

    score = 7
    try:
        score = int(re.search(r'\d+', parts[0]).group())
    except:
        pass

    teacher_rep = parts[1].strip() if len(parts) > 1 else raw
    methodist_rep = parts[2].strip() if len(parts) > 2 else raw
    #part[0] это оценка, part[1] это отчёт для педагога, part[2] это отчёт для методиста
    return score, teacher_rep, methodist_rep
