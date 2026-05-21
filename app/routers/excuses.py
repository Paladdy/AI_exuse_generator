from fastapi import APIRouter, HTTPException

from app.config import get_settings
from app.models import (
    SITUATION_LABELS,
    ExcuseRequest,
    ExcuseResponse,
    SituationId,
    SituationOption,
)
from app.services.llm import LlmService, LlmServiceError

router = APIRouter(prefix="/api", tags=["excuses"])


@router.get("/situations", response_model=list[SituationOption])
async def list_situations() -> list[SituationOption]:
    return [
        SituationOption(id=sid, label=SITUATION_LABELS[sid])
        for sid in SituationId
    ]


@router.post("/excuse", response_model=ExcuseResponse)
async def generate_excuse(body: ExcuseRequest) -> ExcuseResponse:
    settings = get_settings()
    service = LlmService(settings)

    try:
        raw = await service.generate_excuse(body.situation, body.context)
    except LlmServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return ExcuseResponse(
        situation=body.situation,
        situation_label=SITUATION_LABELS[body.situation],
        excuse=str(raw["excuse"]).strip(),
        plausibility_score=int(raw["plausibility_score"]),
        reason=str(raw["reason"]).strip(),
    )
