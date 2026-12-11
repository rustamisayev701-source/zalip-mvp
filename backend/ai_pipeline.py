"""
AI-пайплайн для ZALIP (Этап 2).
Отвечает за:
1. Анализ загруженного фильма и поиск самых цепляющих 15-секундных сцен (без спойлеров).
2. Нарезку вертикального/горизонтального тизера через FFmpeg.
3. Генерацию короткого СДВГ-хука (2 строки) и подбор голоса под эмоцию сцены.
4. Перевод и озвучку на другие языки (EN, ES и др.).
"""

from dataclasses import dataclass
from typing import Literal

SceneMood = Literal["adrenaline", "mindblow", "chill", "audio"]


@dataclass
class TeaserResult:
    movie_id: str
    hook_text: str
    mood: SceneMood
    voice_profile: str
    clip_path: str


VOICE_PROFILES: dict[SceneMood, str] = {
    "adrenaline": "male_deep_tense",      # Низкий напряжённый голос для триллеров
    "mindblow": "neutral_intriguing",     # Загадочный, с интригой для сай-фая
    "chill": "warm_friendly_fast",        # Лёгкий и бодрый для комедий/вечера
    "audio": "calm_storyteller",          # Атмосферный рассказчик для фона
}


def select_voice_for_mood(mood: SceneMood) -> str:
    """Подбирает тембр ИИ-голоса под настроение сцены."""
    return VOICE_PROFILES.get(mood, "neutral_intriguing")


def process_movie_stub(movie_id: str, source_path: str, mood: SceneMood) -> TeaserResult:
    """
    Заглушка будущего ИИ-пайплайна.
    Здесь будут вызываться:
    - AI Vision / анализ аудиодорожки для поиска кульминационной завязки
    - FFmpeg для вырезки 15-секундного фрагмента
    - LLM для генерации 2-строчного хука
    - TTS с выбранным профилем голоса
    """
    voice = select_voice_for_mood(mood)
    return TeaserResult(
        movie_id=movie_id,
        hook_text="ИИ-хук будет сгенерирован автоматически после подключения моделей.",
        mood=mood,
        voice_profile=voice,
        clip_path=source_path,
    )
