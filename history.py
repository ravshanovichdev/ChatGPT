import json
from datetime import datetime
import os

HISTORY_FILE = "history.json"


def save_history(user_id, user_name, context, answer, role):
    """
    Сохраняет историю переписки в history.json.
    Создаёт файл если его не существует.
    Добавляет новую запись в список.
    """
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    record = {
        "user_id": user_id,
        "user_name": user_name,
        "date": date_str,
        "time": time_str,
        "context": context,
        "answer": answer,
        "role": role
    }

    # Создаём файл если его не существует
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump([record], f, ensure_ascii=False, indent=4)
        return

    # Читаем существующие данные
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            data = []
    except (json.JSONDecodeError, ValueError):
        data = []

    # Добавляем новую запись в список
    data.append(record)

    # Сохраняем обновлённые данные
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def get_user_history(user_id):
    """
    Получает историю переписки для конкретного пользователя.
    
    Args:
        user_id: ID пользователя
        
    Returns:
        Список записей истории пользователя
    """
    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            return []
    except (json.JSONDecodeError, ValueError):
        return []

    return [record for record in data if record.get("user_id") == user_id]
