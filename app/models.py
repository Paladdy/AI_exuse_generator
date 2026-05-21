from enum import Enum

from pydantic import BaseModel, Field


class SituationId(str, Enum):
    LATE_WORK = "late_work"
    NO_HOMEWORK = "no_homework"
    FORGOT_BIRTHDAY = "forgot_birthday"
    MISSED_CALL = "missed_call"
    MISSED_MEETING = "missed_meeting"
    DEADLINE = "deadline"


SITUATION_LABELS: dict[SituationId, str] = {
    SituationId.LATE_WORK: "Опоздал на работу",
    SituationId.NO_HOMEWORK: "Не сделал домашку",
    SituationId.FORGOT_BIRTHDAY: "Забыл про день рождения",
    SituationId.MISSED_CALL: "Не ответил на звонок боссу",
    SituationId.MISSED_MEETING: "Пропустил созвон",
    SituationId.DEADLINE: "Сорвал дедлайн по задаче",
}


class SituationOption(BaseModel):
    id: SituationId
    label: str


class ExcuseRequest(BaseModel):
    situation: SituationId
    context: str | None = Field(
        default=None,
        max_length=300,
        description="Дополнительный контекст от пользователя",
    )


class ExcuseResponse(BaseModel):
    situation: SituationId
    situation_label: str
    excuse: str
    plausibility_score: int = Field(ge=1, le=10)
    reason: str
