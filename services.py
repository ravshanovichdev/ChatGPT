# services.py
import os
import requests
from typing import Optional
from data import OPENAI_API_KEY

WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
EXCHANGE_API_URL = os.getenv("EXCHANGE_API_URL", "https://api.exchangerate.host")

# --- Weather (OpenWeatherMap) ---
def get_weather(city: str) -> Optional[str]:
    if not WEATHER_API_KEY:
        return "❌ Weather API key not configured."
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"q": city, "appid": WEATHER_API_KEY, "units": "metric", "lang": "ru"}
        r = requests.get(url, params=params, timeout=10)
        if r.status_code != 200:
            return f"❌ Ошибка получения погоды: {r.text}"
        j = r.json()
        desc = j["weather"][0]["description"].capitalize()
        temp = j["main"]["temp"]
        feels = j["main"]["feels_like"]
        humidity = j["main"]["humidity"]
        wind = j["wind"].get("speed", 0)
        return f"{city.capitalize()}: {desc}. Темп: {temp}°C (ощущается как {feels}°C). Влажность: {humidity}%.\nВетер: {wind} м/с."
    except Exception as e:
        return f"❌ Ошибка при запросе погоды: {str(e)}"

# --- Currency rates (multiple APIs with fallback) ---
def get_rate(base: str, target: str) -> Optional[str]:
    base = base.upper().strip()
    target = target.upper().strip()
    
    if base == target:
        return f"❌ Нельзя конвертировать {base} в {base}"
    
    # Попытка 1: exchangerate-api.com (бесплатный, не требует ключа)
    try:
        url = "https://api.exchangerate-api.com/v4/latest/" + base
        r = requests.get(url, timeout=8)
        if r.status_code == 200:
            data = r.json()
            rate = data.get("rates", {}).get(target)
            if rate:
                return f"💱 1 {base} = {rate:.4f} {target}"
    except Exception:
        pass
    
    # Попытка 2: exchangerate.host (бесплатный)
    try:
        url = f"{EXCHANGE_API_URL}/latest"
        params = {"base": base, "symbols": target}
        r = requests.get(url, params=params, timeout=8)
        if r.status_code == 200:
            data = r.json()
            rate = data.get("rates", {}).get(target)
            if rate:
                return f"💱 1 {base} = {rate:.4f} {target}"
    except Exception:
        pass
    
    # Попытка 3: frankfurter.app (если поддерживает валюты)
    try:
        url = "https://api.frankfurter.app/latest"
        params = {"from": base, "to": target}
        r = requests.get(url, params=params, timeout=8)
        if r.status_code == 200:
            data = r.json()
            rate = data.get("rates", {}).get(target)
            if rate:
                return f"💱 1 {base} = {rate:.4f} {target}"
    except Exception:
        pass
    
    return f"❌ Не удалось получить курс {base} → {target}. Проверьте правильность кодов валют (например: USD, EUR, RUB, UZS)"


# --- News (NewsAPI) ---
def get_top_news(q: str = "", country: str = "us", page_size: int = 5) -> Optional[str]:
    if not NEWS_API_KEY:
        return "❌ News API key not configured."
    try:
        url = "https://newsapi.org/v2/top-headlines" if not q else "https://newsapi.org/v2/everything"
        params = {"apiKey": NEWS_API_KEY, "pageSize": page_size}
        if q:
            params["q"] = q
        else:
            params["country"] = country
        r = requests.get(url, params=params, timeout=8)
        if r.status_code != 200:
            return f"❌ Ошибка NewsAPI: {r.text}"
        j = r.json()
        articles = j.get("articles", [])[:page_size]
        if not articles:
            return "❌ Новостей не найдено."
        lines = []
        for a in articles:
            title = a.get("title", "Без названия")
            src = a.get("source", {}).get("name", "Неизвестный источник")
            url = a.get("url", "")
            lines.append(f"• {title} — {src}\n{url}")
        return "\n\n".join(lines)
    except Exception as e:
        return f"❌ Ошибка при запросе новостей: {str(e)}"

# --- OpenAI image generation helper (using new OpenAI client) ---
def generate_image(prompt: str, n: int = 1, size: str = "1024x1024") -> dict:
    from openai import OpenAI  # pyright: ignore[reportMissingImports]
    
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY not set")
    
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    # DALL-E 3 поддерживает только размеры "1024x1024", "1792x1024", "1024x1792"
    # и не поддерживает параметр n (всегда генерирует 1 изображение)
    dall_e_3_sizes = ["1024x1024", "1792x1024", "1024x1792"]
    
    # Если размер не поддерживается DALL-E 3, используем DALL-E 2
    if size not in dall_e_3_sizes:
        try:
            response = client.images.generate(
                model="dall-e-2",
                prompt=prompt,
                n=n,
                size=size
            )
            return {
                "data": [
                    {"url": img.url} for img in response.data
                ]
            }
        except Exception as e:
            raise RuntimeError(f"Ошибка генерации изображения (DALL-E 2): {e}")
    
    # Пробуем DALL-E 3
    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size=size,
            quality="standard"
            # DALL-E 3 всегда генерирует только 1 изображение, параметр n не поддерживается
        )
        return {
            "data": [
                {"url": img.url} for img in response.data
            ]
        }
    except Exception as e:
        # Если DALL-E 3 не работает, пробуем DALL-E 2
        try:
            response = client.images.generate(
                model="dall-e-2",
                prompt=prompt,
                n=n,
                size=size
            )
            return {
                "data": [
                    {"url": img.url} for img in response.data
                ]
            }
        except Exception as e2:
            raise RuntimeError(f"Ошибка генерации изображения: {e}")
