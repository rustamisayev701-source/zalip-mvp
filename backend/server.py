import json
import mimetypes
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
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


class ZalipHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_path: Path):
        if not file_path.exists() or not file_path.is_file():
            self.send_error(404, "Not Found")
            return
        mime, _ = mimetypes.guess_type(str(file_path))
        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/teasers":
            return self._send_json(200, {"teasers": TEASERS})

        if path.startswith("/api/watch/"):
            movie_id = path.removeprefix("/api/watch/")
            token = parse_qs(parsed.query).get("token", [""])[0]
            if not token or WATCH_TOKENS.get(token) != movie_id:
                return self._send_json(403, {"detail": "Доступ только через кнопку «Смотреть»"})
            movie = next((m for m in TEASERS if m["id"] == movie_id), None)
            return self._send_json(200, {"access": True, "movie": movie})

        if path == "/":
            return self._send_file(FRONTEND_DIR / "index.html")
        if path == "/watch":
            return self._send_file(FRONTEND_DIR / "watch.html")

        safe_path = (FRONTEND_DIR / path.lstrip("/")).resolve()
        if str(safe_path).startswith(str(FRONTEND_DIR.resolve())):
            return self._send_file(safe_path)
        self.send_error(404, "Not Found")

    def do_POST(self):
        path = urlparse(self.path).path
        if path.startswith("/api/watch-token/"):
            movie_id = path.removeprefix("/api/watch-token/")
            movie = next((m for m in TEASERS if m["id"] == movie_id), None)
            if not movie:
                return self._send_json(404, {"detail": "Фильм не найден"})
            token = secrets.token_urlsafe(16)
            WATCH_TOKENS[token] = movie_id
            return self._send_json(200, {"token": token, "movie_id": movie_id})
        self.send_error(404, "Not Found")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), ZalipHandler)
    print("ZALIP server running on http://127.0.0.1:8000")
    server.serve_forever()
