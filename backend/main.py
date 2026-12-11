import secrets
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="ZALIP API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

# Временное хранилище одноразовых токенов доступа к скрытой странице плеера
WATCH_TOKENS: dict[str, str] = {}

TEASERS = [
    {
        "id": "bunker-2099",
        "title": "БУНКЕР 2099",
        "genre": "Сай-фай • Триллер",
        "mood": "mindblow",
        "mood_label": "🤯 Взрыв мозга",
        "duration": 15,
        "hook": "Представь: ты просыпаешься в бункере, а на часах 2099 год. И снаружи кто-то стучит.",
        "voice_style": "Загадочный, низкий",
        "gradient": "linear-gradient(135deg, rgba(225,29,72,0.45), rgba(109,40,217,0.55))",
        "year": 2025,
        "rating": "8.4",
    },
    {
        "id": "neon-rain",
        "title": "НЕОНОВЫЙ ДОЖДЬ",
        "genre": "Киберпанк • Экшн",
        "mood": "adrenaline",
        "mood_label": "🔥 Напряжённо",
        "duration": 15,
        "hook": "У него есть 15 минут, чтобы стереть свою память, пока за ним не пришли.",
        "voice_style": "Жёсткий, динамичный",
        "gradient": "linear-gradient(135deg, rgba(255,46,99,0.5), rgba(139,92,246,0.5))",
        "year": 2024,
        "rating": "8.1",
    },
    {
        "id": "dinner-in-rome",
        "title": "УЖИН В РИМЕ",
        "genre": "Комедия • Лёгкое",
        "mood": "chill",
        "mood_label": "🍿 На 20 минут",
        "duration": 15,
        "hook": "Двое незнакомцев перепутали чемоданы в аэропорту — и оказались на чужой свадьбе.",
        "voice_style": "Бодрый, дружелюбный",
        "gradient": "linear-gradient(135deg, rgba(244,63,94,0.4), rgba(168,85,247,0.5))",
        "year": 2025,
        "rating": "7.8",
    },
    {
        "id": "night-frequency",
        "title": "НОЧНАЯ ЧАСТОТА",
        "genre": "Мистика • Аудио-история",
        "mood": "audio",
        "mood_label": "🎧 Фоном в уши",
        "duration": 15,
        "hook": "В 3:17 ночи радио поймало волну, которой не существует ни на одной карте.",
        "voice_style": "Спокойный рассказчик",
        "gradient": "linear-gradient(135deg, rgba(190,18,60,0.45), rgba(91,33,182,0.6))",
        "year": 2026,
        "rating": "8.6",
    },
]


@app.get("/api/teasers")
def get_teasers():
    return {"teasers": TEASERS}


@app.post("/api/watch-token/{movie_id}")
def create_watch_token(movie_id: str):
    movie = next((m for m in TEASERS if m["id"] == movie_id), None)
    if not movie:
        raise HTTPException(status_code=404, detail="Фильм не найден")
    token = secrets.token_urlsafe(16)
    WATCH_TOKENS[token] = movie_id
    return {"token": token, "movie_id": movie_id}


@app.get("/api/watch/{movie_id}")
def verify_watch_access(movie_id: str, token: str = ""):
    expected_movie = WATCH_TOKENS.get(token)
    if not token or expected_movie != movie_id:
        raise HTTPException(status_code=403, detail="Доступ только через кнопку «Смотреть»")
    movie = next((m for m in TEASERS if m["id"] == movie_id), None)
    return {"access": True, "movie": movie}


@app.get("/")
def serve_index():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/watch")
def serve_watch():
    return FileResponse(FRONTEND_DIR / "watch.html")


app.mount("/", StaticFiles(directory=FRONTEND_DIR), name="static")
