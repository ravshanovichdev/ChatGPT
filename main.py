from aiogram import Bot, Dispatcher, types, executor
from data import BOT_TOKEN
from chatgpt import chatgpt_text, speech_to_text
from history import save_history, get_user_history
import os
import asyncio


if not os.path.exists("voices"):
    os.mkdir("voices")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

user_roles = {}


def get_role_keyboard():
    role_keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    role_keyboard.add(
        types.KeyboardButton("🎬 Director"),
        types.KeyboardButton("🌐 Translator"),
        types.KeyboardButton("👑 Boss"),
        types.KeyboardButton("📜 History")
    )
    return role_keyboard


def get_main_keyboard():
    main_keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    main_keyboard.add(
        types.KeyboardButton("🔄 Сменить роль"),
        types.KeyboardButton("📜 History")
    )
    return main_keyboard


@dp.message_handler(commands=["start"])
async def start(message: types.Message):
    await message.answer(
        "👋 Привет! Выбери роль для общения:",
        reply_markup=get_role_keyboard()
    )


@dp.message_handler(lambda message: message.text == "🔄 Сменить роль")
async def change_role_handler(message: types.Message):
    await message.answer(
        "👋 Выбери новую роль для общения:",
        reply_markup=get_role_keyboard()
    )


@dp.message_handler(lambda message: message.text == "📜 History")
async def show_history_handler(message: types.Message):
    user_id = message.from_user.id
    
    try:
        history = get_user_history(user_id)
        
        if not history:
            await message.answer("История пуста.", reply_markup=get_main_keyboard() if user_id in user_roles else get_role_keyboard())
            return

        text = "📜 История переписки:\n\n"
        for h in history[-10:]:
            role_emoji = {
                "director": "🎬",
                "translator": "🌐",
                "boss": "👑"
            }.get(h.get("role", ""), "🤖")
            
            text += f"{role_emoji} {h.get('date', 'N/A')} {h.get('time', 'N/A')}\n"
            text += f"💬 Вы: {h.get('context', 'N/A')}\n"
            text += f"🤖 Бот: {h.get('answer', 'N/A')}\n\n"
        
        keyboard = get_main_keyboard() if user_id in user_roles else get_role_keyboard()
        await message.answer(text, reply_markup=keyboard)
    except Exception as e:
        keyboard = get_main_keyboard() if user_id in user_roles else get_role_keyboard()
        await message.answer(f"Ошибка при загрузке истории: {str(e)}", reply_markup=keyboard)


@dp.message_handler(lambda message: message.text in ["🎬 Director", "🌐 Translator", "👑 Boss"])
async def role_callback(message: types.Message):
    role_map = {
        "🎬 Director": "director",
        "🌐 Translator": "translator",
        "👑 Boss": "boss"
    }
    
    role = role_map.get(message.text)
    if not role:
        return
    
    user_id = message.from_user.id
    user_roles[user_id] = role 

    role_messages = {
        "director": "Director",
        "translator": "Translator",
        "boss": "Boss"
    }
    
    role_descriptions = {
        "director": "🎬 Director — креативный режиссёр",
        "translator": "🌐 Translator — переводчик",
        "boss": "👑 Boss — строгий руководитель"
    }

    role_message = role_messages.get(role, role.capitalize())
    await message.answer(role_message)
    
    await message.answer(
        f"✅ Роль установлена: {role_descriptions.get(role, 'Роль установлена')}",
        reply_markup=get_main_keyboard()
    )


@dp.message_handler()
async def main_handler(message: types.Message):
    user_id = message.from_user.id
    
    if user_id not in user_roles:
        await message.answer(
            "⚠️ Пожалуйста, сначала выбери роль командой /start",
            reply_markup=get_role_keyboard()
        )
        return
    
    role = user_roles[user_id]
    user_text = message.text
    
    first_message = await bot.send_message(
        message.chat.id, 
        "Запрос обрабатывается"
    )
    
    try:
        response = await asyncio.to_thread(chatgpt_text, user_text, role)
        
        await first_message.delete()
        await bot.send_message(message.chat.id, response)

        save_history(
            user_id=user_id,
            user_name=message.from_user.full_name,
            context=user_text,
            answer=response,
            role=role
        )
        
    except Exception as e:
        await first_message.delete()
        await bot.send_message(
            message.chat.id,
            f"❌ Произошла ошибка: {str(e)}\n\nПопробуй ещё раз."
        )


@dp.message_handler(content_types=types.ContentTypes.VOICE)
async def audio_handler(message: types.Message):
    user_id = message.from_user.id
    
    if user_id not in user_roles:
        await message.answer(
            "⚠️ Пожалуйста, сначала выбери роль командой /start",
            reply_markup=get_role_keyboard()
        )
        return
    
    role = user_roles[user_id]
    
    processing_message = await bot.send_message(
        message.chat.id,
        "Запрос обрабатывается"
    )
    
    save_path = None
    try:
        voice = message.voice
        file_id = voice.file_id
        file = await bot.get_file(file_id)
        file_path = file.file_path
        save_path = f"voices/{file_id}.ogg"
        
        await bot.download_file(file_path, save_path)
        
        prompt = await asyncio.to_thread(speech_to_text, save_path)
        
        if os.path.exists(save_path):
            os.remove(save_path)
            save_path = None
        
        response = await asyncio.to_thread(chatgpt_text, prompt, role)
        
        await processing_message.delete()
        await bot.send_message(message.chat.id, response)
        
        save_history(
            user_id=user_id,
            user_name=message.from_user.full_name,
            context=prompt,
            answer=response,
            role=role
        )
        
    except Exception as e:
        if processing_message:
            await processing_message.delete()
        
        await bot.send_message(
            message.chat.id,
            f"❌ Ошибка при обработке голосового сообщения: {str(e)}"
        )
        
        if save_path and os.path.exists(save_path):
            os.remove(save_path)


if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
