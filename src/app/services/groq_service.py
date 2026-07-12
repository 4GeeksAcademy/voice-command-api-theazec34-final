import io
import json

from groq import Groq

from src.app.core.config import get_settings

SYSTEM_PROMPT = """
Eres un router de comandos de voz para una app de tareas.
Analiza lo que dice el usuario y responde SOLO con un JSON válido, sin texto extra.
Endpoints disponibles:
- GET /tasks → listar tareas. params: {}
- POST /tasks → crear tarea. params: {"title": "..."} (done opcional, default false)
- PUT /tasks/{id} → reemplazar tarea completa. params: {"task_id": N, "title": "...", "done": true/false}
- PATCH /tasks/{id} → actualizar parcial. params: {"task_id": N, "title": "..." y/o "done": true/false}
- DELETE /tasks/{id} → eliminar. params: {"task_id": N}
Formato EXACTO de respuesta:
{
  "endpoint": "/tasks",
  "method": "POST",
  "params": { "title": "Comprar leche" }
}
Para PUT/PATCH/DELETE incluye task_id dentro de params.
Responde SOLO el JSON, nada más.
"""

MIME_BY_SUFFIX = {
    "webm": "audio/webm",
    "ogg": "audio/ogg",
    "wav": "audio/wav",
    "mp3": "audio/mpeg",
    "m4a": "audio/mp4",
    "mp4": "audio/mp4",
}


def _guess_mime_type(filename: str) -> str:
    suffix = filename.rsplit(".", 1)[-1].lower() if "." in filename else "webm"
    return MIME_BY_SUFFIX.get(suffix, "audio/webm")


def parse_instruction(transcription: str) -> dict:
    settings = get_settings()
    client = Groq(api_key=settings.groq_api_key)
    response = client.chat.completions.create(
        model=settings.groq_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": transcription},
        ],
        temperature=0,
    )
    content = response.choices[0].message.content.strip()

    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()
    return json.loads(content)


def transcribe_audio(
    audio_bytes: bytes,
    filename: str,
    language: str | None = None,
) -> str:
    if not audio_bytes:
        raise ValueError("No audio was received. Record again and speak for a few seconds.")

    settings = get_settings()
    client = Groq(api_key=settings.groq_api_key)

    safe_name = filename or "command.webm"
    mime_type = _guess_mime_type(safe_name)

    kwargs: dict = {
        "file": (safe_name, audio_bytes, mime_type),
        "model": settings.groq_transcription_model,
    }
    if language:
        kwargs["language"] = language

    try:
        transcription = client.audio.transcriptions.create(**kwargs)
    except Exception as exc:
        raise ValueError(f"Groq could not transcribe the audio: {exc}") from exc

    text = (getattr(transcription, "text", None) or "").strip()
    if not text:
        raise ValueError(
            "Whisper returned empty text. Speak for at least 3 seconds, closer to the mic."
        )

    return text