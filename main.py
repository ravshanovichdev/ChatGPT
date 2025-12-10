# from aiogram import Bot, Dispatcher, types, executor
# from data import BOT_TOKEN
# from chatgpt import chatgpt_text, speech_to_text
# from history import save_history, get_user_history
# import os
# import asyncio


# if not os.path.exists("voices"):
#     os.mkdir("voices")

# bot = Bot(token=BOT_TOKEN)
# dp = Dispatcher(bot)

# user_roles = {}


# def get_role_keyboard():
#     role_keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
#     role_keyboard.add(
#         types.KeyboardButton("🎬 Director"),
#         types.KeyboardButton("🌐 Translator"),
#         types.KeyboardButton("👑 Boss"),
#         types.KeyboardButton("📜 History")
#     )
#     return role_keyboard


# def get_main_keyboard():
#     main_keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
#     main_keyboard.add(
#         types.KeyboardButton("🔄 Сменить роль"),
#         types.KeyboardButton("📜 History")
#     )
#     return main_keyboard


# @dp.message_handler(commands=["start"])
# async def start(message: types.Message):
#     await message.answer(
#         "👋 Привет! Выбери роль для общения:",
#         reply_markup=get_role_keyboard()
#     )


# @dp.message_handler(lambda message: message.text == "🔄 Сменить роль")
# async def change_role_handler(message: types.Message):
#     await message.answer(
#         "👋 Выбери новую роль для общения:",
#         reply_markup=get_role_keyboard()
#     )


# @dp.message_handler(lambda message: message.text == "📜 History")
# async def show_history_handler(message: types.Message):
#     user_id = message.from_user.id
    
#     try:
#         history = get_user_history(user_id)
        
#         if not history:
#             await message.answer("История пуста.", reply_markup=get_main_keyboard() if user_id in user_roles else get_role_keyboard())
#             return

#         text = "📜 История переписки:\n\n"
#         for h in history[-10:]:
#             role_emoji = {
#                 "director": "🎬",
#                 "translator": "🌐",
#                 "boss": "👑"
#             }.get(h.get("role", ""), "🤖")
            
#             text += f"{role_emoji} {h.get('date', 'N/A')} {h.get('time', 'N/A')}\n"
#             text += f"💬 Вы: {h.get('context', 'N/A')}\n"
#             text += f"🤖 Бот: {h.get('answer', 'N/A')}\n\n"
        
#         keyboard = get_main_keyboard() if user_id in user_roles else get_role_keyboard()
#         await message.answer(text, reply_markup=keyboard)
#     except Exception as e:
#         keyboard = get_main_keyboard() if user_id in user_roles else get_role_keyboard()
#         await message.answer(f"Ошибка при загрузке истории: {str(e)}", reply_markup=keyboard)


# @dp.message_handler(lambda message: message.text in ["🎬 Director", "🌐 Translator", "👑 Boss"])
# async def role_callback(message: types.Message):
#     role_map = {
#         "🎬 Director": "director",
#         "🌐 Translator": "translator",
#         "👑 Boss": "boss"
#     }
    
#     role = role_map.get(message.text)
#     if not role:
#         return
    
#     user_id = message.from_user.id
#     user_roles[user_id] = role 

#     role_messages = {
#         "director": "Director",
#         "translator": "Translator",
#         "boss": "Boss"
#     }
    
#     role_descriptions = {
#         "director": "🎬 Director — креативный режиссёр",
#         "translator": "🌐 Translator — переводчик",
#         "boss": "👑 Boss — строгий руководитель"
#     }

#     role_message = role_messages.get(role, role.capitalize())
#     await message.answer(role_message)
    
#     await message.answer(
#         f"✅ Роль установлена: {role_descriptions.get(role, 'Роль установлена')}",
#         reply_markup=get_main_keyboard()
#     )


# @dp.message_handler()
# async def main_handler(message: types.Message):
#     user_id = message.from_user.id
    
#     if user_id not in user_roles:
#         await message.answer(
#             "⚠️ Пожалуйста, сначала выбери роль командой /start",
#             reply_markup=get_role_keyboard()
#         )
#         return
    
#     role = user_roles[user_id]
#     user_text = message.text
    
#     first_message = await bot.send_message(
#         message.chat.id, 
#         "Запрос обрабатывается"
#     )
    
#     try:
#         response = await asyncio.to_thread(chatgpt_text, user_text, role)
        
#         await first_message.delete()
#         await bot.send_message(message.chat.id, response)

#         save_history(
#             user_id=user_id,
#             user_name=message.from_user.full_name,
#             context=user_text,
#             answer=response,
#             role=role
#         )
        
#     except Exception as e:
#         await first_message.delete()
#         await bot.send_message(
#             message.chat.id,
#             f"❌ Произошла ошибка: {str(e)}\n\nПопробуй ещё раз."
#         )


# @dp.message_handler(content_types=types.ContentTypes.VOICE)
# async def audio_handler(message: types.Message):
#     user_id = message.from_user.id
    
#     if user_id not in user_roles:
#         await message.answer(
#             "⚠️ Пожалуйста, сначала выбери роль командой /start",
#             reply_markup=get_role_keyboard()
#         )
#         return
    
#     role = user_roles[user_id]
    
#     processing_message = await bot.send_message(
#         message.chat.id,
#         "Запрос обрабатывается"
#     )
    
#     save_path = None
#     try:
#         voice = message.voice
#         file_id = voice.file_id
#         file = await bot.get_file(file_id)
#         file_path = file.file_path
#         save_path = f"voices/{file_id}.ogg"
        
#         await bot.download_file(file_path, save_path)
        
#         prompt = await asyncio.to_thread(speech_to_text, save_path)
        
#         if os.path.exists(save_path):
#             os.remove(save_path)
#             save_path = None
        
#         response = await asyncio.to_thread(chatgpt_text, prompt, role)
        
#         await processing_message.delete()
#         await bot.send_message(message.chat.id, response)
        
#         save_history(
#             user_id=user_id,
#             user_name=message.from_user.full_name,
#             context=prompt,
#             answer=response,
#             role=role
#         )
        
#     except Exception as e:
#         if processing_message:
#             await processing_message.delete()
        
#         await bot.send_message(
#             message.chat.id,
#             f"❌ Ошибка при обработке голосового сообщения: {str(e)}"
#         )
        
#         if save_path and os.path.exists(save_path):
#             os.remove(save_path)


# if __name__ == "__main__":
#     executor.start_polling(dp, skip_updates=True)

import os
import logging
from aiogram import Bot, Dispatcher, types, executor  # pyright: ignore[reportMissingImports]
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton  # pyright: ignore[reportMissingImports]
from data import BOT_TOKEN
from chatgpt import ask_openai
import services
from history import save_history, get_user_history 

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

user_state_store = {}
user_roles = {}

roles_kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
roles_kb.add(
    KeyboardButton("💻 Код"),
    KeyboardButton("🇬🇧 Английский"),
    KeyboardButton("⚠️ Строгий"),
    KeyboardButton("🤬 Маты"),
    KeyboardButton("🙂 Обычный"),
    KeyboardButton("📜 История"),  
    KeyboardButton("⬅️ Назад")
)

main_kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
main_kb.add(
    KeyboardButton("🎭 Режимы (Mode)"),
    KeyboardButton("🖼 Изображение"),
    KeyboardButton("⛅ Погода"),
    KeyboardButton("💱 Курсы"),
    KeyboardButton("📰 Новости"),
    KeyboardButton("✍️ Генераторы текста"),
    KeyboardButton("📜 История")
)

text_gen_kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
text_gen_kb.add(
    KeyboardButton("📝 Пост"),
    KeyboardButton("📖 Стих"),
    KeyboardButton("💼 Резюме"),
    KeyboardButton("📚 Рассказ"),
    KeyboardButton("🙂 Обычный"),
    KeyboardButton("⬅️ Назад")
)

@dp.message_handler(commands=["start", "help"])
async def start_cmd(message: types.Message):
    await message.answer("👋 Привет! Добро пожаловать!\n\nВыберите режим или функцию:", reply_markup=main_kb)

@dp.message_handler(lambda msg: msg.text == "📜 История")
async def history_handler(message: types.Message):
    user_id = message.from_user.id
    try:
        hist = get_user_history(user_id)

        if not hist:
            await message.answer("📭 История пока пустая.", reply_markup=main_kb)
            return

        text = "📜 История последних сообщений:\n\n"

        for h in hist[-10:]:
            date = h.get('date', 'N/A')
            time = h.get('time', 'N/A')
            context = h.get('context', 'N/A')
            answer = h.get('answer', 'N/A')
            role = h.get('role', 'обычный')
            
            text += f"🕒 {date} {time}\n"
            text += f"👤 Вы: {context}\n"
            text += f"🤖 Ответ: {answer}\n"
            text += f"🎭 Режим: {role}\n\n"

        await message.answer(text, reply_markup=main_kb)
    except Exception as e:
        await message.answer(f"❌ Ошибка при загрузке истории: {str(e)}", reply_markup=main_kb)

# @dp.message_handler()
# async def all_messages(message: types.Message):
#     uid = message.from_user.id
#     state = user_state_store.get(uid)
    
#     # Проверка на None и пустой текст
#     if not message.text:
#         await message.reply("❌ Пожалуйста, отправьте текстовое сообщение.", reply_markup=main_kb)
#         return
    
#     txt = message.text.strip()
    
#     # Если текст пустой после strip
#     if not txt:
#         await message.reply("❌ Пожалуйста, отправьте непустое сообщение.", reply_markup=main_kb)
#         return

#     if txt.lower() in ["режимы (mode)", "🎭 режимы (mode)", "режимы", "mode"]:
#         await message.reply("🎭 Выберите роль:", reply_markup=roles_kb)
#         return

#     if txt in ["💻 Код", "🇬🇧 Английский", "⚠️ Строгий", "🤬 Маты", "🙂 Обычный"]:
#         role_map = {
#             "💻 Код": "code",
#             "🇬🇧 Английский": "english",
#             "⚠️ Строгий": "strict",
#             "🤬 Маты": "insult",
#             "🙂 Обычный": None,
#         }
#         role = role_map.get(txt)
#         if role:
#             user_roles[uid] = role
#             await message.reply(f"🎭 Режим установлен: {txt}", reply_markup=main_kb)
#         else:
#             user_roles.pop(uid, None)
#             await message.reply("🎭 Режим сброшен → Обычный.", reply_markup=main_kb)
#         return

#     if txt == "🖼 Изображение":
#         await message.reply("🎨 Напиши описание для генерации изображения:", reply_markup=main_kb)
#         user_state_store[uid] = "image"
#         return

#     if txt == "⛅ Погода":
#         await message.reply("🌍 Напиши город (например: Tashkent):", reply_markup=main_kb)
#         user_state_store[uid] = "weather"
#         return

#     if txt == "💱 Курсы":
#         await message.reply("💱 Формат: USD UZS", reply_markup=main_kb)
#         user_state_store[uid] = "currency"
#         return

#     if txt == "📰 Новости":
#         await message.reply("🔎 Поиск новостей: напиши запрос или оставь пустым.", reply_markup=main_kb)
#         user_state_store[uid] = "news"
#         return

#     if txt == "✍️ Генераторы текста":
#         await message.reply("Выбери тип текста:", reply_markup=text_gen_kb)
#         return

#     if txt in ["📝 Пост", "📖 Стих", "💼 Резюме", "📚 Рассказ", "🙂 Обычный"]:
#         typ_map = {
#             "📝 Пост": "post",
#             "📖 Стих": "poem",
#             "💼 Резюме": "resume",
#             "📚 Рассказ": "story",
#             "🙂 Обычный": "ordinary_",
#         }
#         typ = typ_map.get(txt)
#         if typ:
#             user_state_store[uid] = f"awaiting_text_{typ}"
#             await message.reply("✍️ Напиши тему / ТЗ:", reply_markup=text_gen_kb)
#         else:
#             user_state_store.pop(uid, None)
#             await message.reply("🔙 Главное меню:", reply_markup=main_kb)
#         return

#     if txt == "⬅️ Назад":
#         user_state_store.pop(uid, None)
#         await message.reply("🔙 Главное меню:", reply_markup=main_kb)
#         return

#     if state == "image":
#         await message.reply("🎨 Генерирую изображение, подожди...")
#         try:
#             resp = services.generate_image(txt, n=1, size="1024x1024")
#             data = resp.get("data")
#             if data and isinstance(data, list) and len(data) > 0:
#                 url = data[0].get("url")
#                 if url:
#                     await message.reply_photo(url, caption="Готово! 🎨")
#                 else:
#                     await message.reply("❌ Не удалось получить URL изображения.")
#             else:
#                 await message.reply("❌ Не удалось сгенерировать изображение.")
#         except Exception as e:
#             await message.reply(f"❌ Ошибка генерации: {e}")
#         finally:
#             user_state_store.pop(uid, None)
#         return

#     if state == "weather":
#         res = services.get_weather(txt)
#         await message.reply(res)
#         user_state_store.pop(uid, None)
#         return

#     if state == "currency":
#         parts = txt.split()
#         if len(parts) >= 2:
#             base = parts[0]
#             target = parts[1]
#             res = services.get_rate(base, target)
#         else:
#             res = "❗ Нужно ввести две валюты, например: USD UZS"
#         await message.reply(res)
#         user_state_store.pop(uid, None)
#         return

#     if state == "news":
#         if txt:
#             res = services.get_top_news(q=txt, page_size=5)
#         else:
#             res = services.get_top_news("", country="us", page_size=5)
#         await message.reply(res)
#         user_state_store.pop(uid, None)
#         return

#     if state and state.startswith("awaiting_text_"):
#         typ = state.replace("awaiting_text_", "")
#         prompt_map = {
#             "post": f"Напиши короткий пост по теме: {txt}. 3 варианта.",
#             "poem": f"Напиши стих из 4 строк. Тема: {txt}.",
#             "resume": f"Резюме 500 символов. Тема: {txt}.",
#             "story": f"Короткий рассказ 200–400 слов. Тема: {txt}.",
#             "ordinary_": f"Отвечай просто и понятно: {txt}",
#         }
#         prompt = prompt_map.get(typ, txt)
#         role = user_roles.get(uid)
#         ai_resp = ask_openai(prompt, role)
#         await message.reply(ai_resp)

#         save_history(uid, message.from_user.full_name, txt, ai_resp, role)
#         user_state_store.pop(uid, None)
#         return

#     role = user_roles.get(uid)
#     answer = ask_openai(txt, role)
#     await message.reply(answer)

#     save_history(uid, message.from_user.full_name, txt, answer, role)

@dp.message_handler()
async def all_messages(message: types.Message):
    uid = message.from_user.id
    state = user_state_store.get(uid)

    # Проверка на текст
    if not message.text:
        await message.reply("❌ Пожалуйста, отправьте текстовое сообщение.", reply_markup=main_kb)
        return

    txt = message.text.strip()
    if not txt:
        await message.reply("❌ Пожалуйста, отправьте непустое сообщение.", reply_markup=main_kb)
        return

    # -------- 🔥 СНАЧАЛА ОБРАБОТКА СОСТОЯНИЙ --------

    if state == "image":
        await message.reply("🎨 Генерирую изображение, подожди...")
        try:
            resp = services.generate_image(txt, n=1, size="1024x1024")
            data = resp.get("data")
            if data and isinstance(data, list) and data[0].get("url"):
                await message.reply_photo(data[0]["url"], caption="Готово! 🎨")
            else:
                await message.reply("❌ Не удалось сгенерировать изображение.")
        except Exception as e:
            await message.reply(f"❌ Ошибка генерации: {e}")
        finally:
            user_state_store.pop(uid, None)
        return

    if state == "weather":
        res = services.get_weather(txt)
        await message.reply(res)
        user_state_store.pop(uid, None)
        return

    if state == "currency":
        parts = txt.strip().split()
        if len(parts) >= 2:
            base = parts[0].strip().upper()
            target = parts[1].strip().upper()
            res = services.get_rate(base, target)
        else:
            res = "❗ Нужно ввести две валюты через пробел.\nПример: USD UZS\nИли: EUR RUB"
        await message.reply(res)
        user_state_store.pop(uid, None)
        return

    if state == "news":
        if txt:
            res = services.get_top_news(q=txt, page_size=5)
        else:
            res = services.get_top_news("", country="us", page_size=5)
        await message.reply(res)
        user_state_store.pop(uid, None)
        return

    if state and state.startswith("awaiting_text_"):
        typ = state.replace("awaiting_text_", "")
        prompt_map = {
            "post": f"Напиши короткий пост по теме: {txt}. 3 варианта.",
            "poem": f"Напиши стих из 4 строк. Тема: {txt}.",
            "resume": f"Резюме 500 символов. Тема: {txt}.",
            "story": f"Короткий рассказ 200–400 слов. Тема: {txt}.",
            "ordinary_": f"Отвечай просто и понятно: {txt}",
        }
        prompt = prompt_map.get(typ, txt)
        role = user_roles.get(uid)
        ai_resp = ask_openai(prompt, role)

        await message.reply(ai_resp)
        save_history(uid, message.from_user.full_name, txt, ai_resp, role)
        user_state_store.pop(uid, None)
        return

    # -------- 🔥 ТОЛЬКО ПОСЛЕ СОСТОЯНИЙ — МЕНЮ --------

    if txt.lower() in ["режимы (mode)", "🎭 режимы (mode)", "режимы", "mode"]:
        await message.reply("🎭 Выберите роль:", reply_markup=roles_kb)
        return

    if txt in ["💻 Код", "🇬🇧 Английский", "⚠️ Строгий", "🤬 Маты", "🙂 Обычный"]:
        role_map = {
            "💻 Код": "code",
            "🇬🇧 Английский": "english",
            "⚠️ Строгий": "strict",
            "🤬 Маты": "insult",
            "🙂 Обычный": None,
        }
        role = role_map.get(txt)
        if role:
            user_roles[uid] = role
            await message.reply(f"🎭 Режим установлен: {txt}", reply_markup=main_kb)
        else:
            user_roles.pop(uid, None)
            await message.reply("🎭 Режим сброшен → Обычный.", reply_markup=main_kb)
        return

    if txt == "🖼 Изображение":
        await message.reply("🎨 Напиши описание для генерации:", reply_markup=main_kb)
        user_state_store[uid] = "image"
        return

    if txt == "⛅ Погода":
        await message.reply("🌍 Напиши город:", reply_markup=main_kb)
        user_state_store[uid] = "weather"
        return

    if txt == "💱 Курсы":
        await message.reply("💱 Формат: USD UZS", reply_markup=main_kb)
        user_state_store[uid] = "currency"
        return

    if txt == "📰 Новости":
        await message.reply("🔎 Поиск новостей:", reply_markup=main_kb)
        user_state_store[uid] = "news"
        return

    if txt == "✍️ Генераторы текста":
        await message.reply("Выбери тип текста:", reply_markup=text_gen_kb)
        return

    if txt in ["📝 Пост", "📖 Стих", "💼 Резюме", "📚 Рассказ", "🙂 Обычный"]:
        typ_map = {
            "📝 Пост": "post",
            "📖 Стих": "poem",
            "💼 Резюме": "resume",
            "📚 Рассказ": "story",
            "🙂 Обычный": "ordinary_",
        }
        typ = typ_map.get(txt)
        if typ:
            user_state_store[uid] = f"awaiting_text_{typ}"
            await message.reply("✍️ Напиши тему:", reply_markup=text_gen_kb)
        else:
            user_state_store.pop(uid, None)
            await message.reply("🔙 Главное меню:", reply_markup=main_kb)
        return

    if txt == "⬅️ Назад":
        user_state_store.pop(uid, None)
        await message.reply("🔙 Главное меню:", reply_markup=main_kb)
        return

    # -------- 🔥 И ТОЛЬКО В КОНЦЕ — GPT --------

    role = user_roles.get(uid)
    answer = ask_openai(txt, role)

    await message.reply(answer)
    save_history(uid, message.from_user.full_name, txt, answer, role)



if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
