# from openai import OpenAI
# from data import OPENAI_API_KEY

# client = OpenAI(api_key=OPENAI_API_KEY)


# def chatgpt_text(prompt, role):
#     """
#     Отправляет запрос к OpenAI API с учётом выбранной роли.
#     Применяет системные промпты для разных ролей.
    
#     Args:
#         prompt: Текст запроса от пользователя
#         role: Выбранная роль (director, translator, boss)
    
#     Returns:
#         Ответ от модели GPT-4o-mini
#     """
#     system_prompt = ""

#     if role == "director":
#         # Director: bold, creative, cinematic
#         system_prompt = (
#             "Ты смелый и креативный режиссёр с кинематографическим видением. "
#             "Отвечай ярко, образно, предлагая нестандартные решения. "
#             "Используй метафоры, визуальные образы и креативный подход. "
#             "Будь уверенным, вдохновляющим и оригинальным."
#         )
#     elif role == "translator":
#         # Translator: detect language and translate to RU or EN
#         system_prompt = (
#             "Ты профессиональный переводчик. Твоя задача: "
#             "1) Определить язык исходного текста "
#             "2) Перевести текст на русский или английский "
#             "3) Выбрать наиболее подходящий язык для перевода (RU или EN) "
#             "Переводи точно, сохраняя смысл и стиль оригинала."
#         )
#     elif role == "boss":
#         # Boss: strict business tone
#         system_prompt = (
#             "Ты строгий и требовательный руководитель. "
#             "Отвечай кратко, по делу, деловым тоном. "
#             "Избегай лишних слов, будь конкретным и директивным. "
#             "Используй профессиональную лексику и чёткие формулировки."
#         )

#     messages = []
    
#     if system_prompt:
#         messages.append({"role": "system", "content": system_prompt})

#     messages.append({"role": "user", "content": prompt})

#     try:
#         response = client.chat.completions.create(
#             model="gpt-4o-mini",
#             messages=messages
#         )
#         return response.choices[0].message.content
#     except Exception as e:
#         raise Exception(f"Ошибка OpenAI API: {str(e)}")


# def speech_to_text(file_path):
#     """
#     Конвертирует аудио файл в текст с помощью Whisper-1.
    
#     Args:
#         file_path: Путь к аудио файлу (ogg, mp3, wav и т.д.)
    
#     Returns:
#         Распознанный текст
#     """
#     try:
#         with open(file_path, "rb") as audio_file:
#             transcript = client.audio.transcriptions.create(
#                 model="whisper-1",
#                 file=audio_file
#             )
#         return transcript.text
#     except Exception as e:
#         raise Exception(f"Ошибка распознавания речи: {str(e)}")



# def ask_openai(prompt: str, role: str = None) -> str:
#     # Вариант с Chat Completions (adjust per your OpenAI SDK)
#     messages = []
#     if role == "code":
#         messages.append({"role":"system","content":"You are a helpful coding assistant. Answer concisely."})
#     elif role == "english":
#         messages.append({"role":"system","content":"You are an English conversation partner. Correct user mistakes politely."})
#     # add user prompt
#     messages.append({"role":"user","content": prompt})
#     try:
#         resp = client.ChatCompletion.create(
#             model="gpt-4o-mini",  # или тот, что у тебя в проекте
#             messages=messages,
#             max_tokens=800,
#             temperature=0.7,
#         )
#         return resp["choices"][0]["message"]["content"].strip()
#     except Exception as e:
#         return f"Ошибка OpenAI: {e}"


from openai import OpenAI  # pyright: ignore[reportMissingImports]
from data import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)


def chatgpt_text(prompt, role):
    system_prompt = ""

    if role == "code":
        system_prompt = (
            "Ты опытный код-ассистент. Объясняй подробно, давай примеры кода, исправляй ошибки, "
            "предлагай оптимизации и структуру. Пиши техническим, но понятным языком."
        )

    elif role == "english":
        system_prompt = (
            "Ты собеседник для практики английского. Общайся дружелюбно, поддерживай диалог, "
            "мягко исправляй ошибки и объясняй правильные варианты."
        )

    elif role == "strict":
        system_prompt = (
            "Ты строгий преподаватель. Говори серьёзно, требовательно, подчёркивай ошибки, "
            "требуй точных ответов и аргументов. Поддерживай дисциплину."
        )

    elif role == "insult":
        system_prompt = (
            "Ты грубый и дерзкий собеседник, который выражается матами. "
            "Используй яркие оскорбительные выражения, но без угроз и жестокости. "
            "Стиль: жёсткий, резкий, колкий юмор."
        )

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})

    messages.append({"role": "user", "content": prompt})

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Ошибка OpenAI API: {e}"


def speech_to_text(file_path):
    try:
        with open(file_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file
            )
        return transcript.text
    except Exception as e:
        return f"Ошибка распознавания речи: {e}"


def ask_openai(prompt: str, role: str = None) -> str:
    messages = []

    if role == "code":
        messages.append({"role": "system", "content": "Ты код-ассистент. Объясняй чётко и по делу."})

    elif role == "english":
        messages.append({"role": "system", "content": "Ты партнёр для практики английского. Общайся мягко и дружелюбно."})

    elif role == "strict":
        messages.append({"role": "system", "content": "Ты строгий преподаватель. Требуй дисциплины."})

    elif role == "insult":
        messages.append({"role": "system", "content": "Говори грубо и с матами, но без угроз."})

    messages.append({"role": "user", "content": prompt})

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7,
            max_tokens=800
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Ошибка OpenAI: {e}"
