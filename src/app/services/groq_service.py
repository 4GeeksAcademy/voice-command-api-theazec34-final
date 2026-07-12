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
    settings = get_settings()
    client = Groq(api_key=settings.groq_api_key)

    kwargs: dict = {
        "file": (filename, audio_bytes),
        "model": settings.groq_transcription_model,
    }
    if language:
        kwargs["language"] = language

    transcription = client.audio.transcriptions.create(**kwargs)
    return transcription.text