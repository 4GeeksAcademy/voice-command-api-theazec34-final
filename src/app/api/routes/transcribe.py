from fastapi import APIRouter, HTTPException, Request, status

from src.app.schemas.voice import InstructionPayload, TranscribeFlowResponse
from src.app.services.executor_service import execute_instruction
from src.app.services.groq_service import parse_instruction, transcribe_audio
from src.app.utils.language import normalize_transcription_language

router = APIRouter(tags=["transcribe"])


@router.get("/")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/transcribe", response_model=TranscribeFlowResponse)
async def transcribe_and_run_flow(request: Request) -> TranscribeFlowResponse:
    content_type = request.headers.get("content-type", "")

    # Modo manual: JSON con texto ya transcrito
    if "application/json" in content_type:
        body = await request.json()
        transcription = str(body.get("transcription", "")).strip()
        if not transcription:
            raise HTTPException(status_code=400, detail="Missing transcription")
    else:
        # Modo audio: multipart/form-data
        form = await request.form()
        audio_file = form.get("file") or form.get("audio")

        if audio_file is None:
            raise HTTPException(status_code=400, detail="No audio file provided")

        audio_bytes = await audio_file.read()
        filename = getattr(audio_file, "filename", "command.webm")
        language = normalize_transcription_language(form.get("language"))
        transcription = transcribe_audio(audio_bytes, filename, language)

    instruction_dict = parse_instruction(transcription)
    instruction = InstructionPayload(**instruction_dict)
    result = execute_instruction(instruction_dict)

    return TranscribeFlowResponse(
        transcription=transcription,
        instruction=instruction,
        result=result,
    )