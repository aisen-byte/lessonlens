from faster_whisper import WhisperModel

model=WhisperModel('base', device='cpu',compute_type='int8')

def transcribe(audio_file):
    segments, info = model.transcribe(audio_file, language='ru') #модель режет аудиофайл на смысловые куски segments и возвращает метаданные info откуда мы берём точную длительность записи в секундах info.duration
    full_text = " ".join([segment.text for segment in segments]) #склеивает в одну строку через пробел
    return full_text.strip(),info.duration