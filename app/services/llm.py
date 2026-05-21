import json
import logging
from typing import Any

import httpx

from app.config import Settings
from app.models import SITUATION_LABELS, SituationId

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Ты — креативный ассистент для шуточного генератора отмазок (только юмор, не вредные советы).
Пиши по-русски, убедительно, без токсичности и без незаконных советов.
Ответ — ТОЛЬКО валидный JSON без markdown:
{
  "excuse": "текст отмазки 2-4 предложения",
  "plausibility_score": целое число 1-10,
  "reason": "одно короткое предложение почему такая оценка правдоподобности"
}"""


class LlmServiceError(Exception):
    pass


class LlmService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def generate_excuse(
        self,
        situation: SituationId,
        context: str | None = None,
    ) -> dict[str, Any]:
        api_key = self._settings.openrouter_api_key.strip()
        if not api_key:
            raise LlmServiceError(
                "OPENROUTER_API_KEY не задан. Скопируйте .env.example → .env"
            )
        if "..." in api_key or len(api_key) < 20:
            raise LlmServiceError(
                "OPENROUTER_API_KEY похож на заглушку из .env.example. "
                "Вставьте реальный ключ: https://openrouter.ai/keys"
            )

        label = SITUATION_LABELS[situation]
        user_parts = [f"Ситуация: {label}."]
        if context and context.strip():
            user_parts.append(f"Дополнительный контекст: {context.strip()}")
        user_parts.append("Сгенерируй одну новую отмазку.")

        payload = {
            "model": self._settings.llm_model,
            "temperature": 0.9,
            "max_tokens": 400,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": " ".join(user_parts)},
            ],
            "response_format": {"type": "json_object"},
        }

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://excuse-generator.local",
            "X-Title": "Excuse Generator",
        }

        url = f"{self._settings.openrouter_base_url.rstrip('/')}/chat/completions"

        async with httpx.AsyncClient(timeout=self._settings.request_timeout_sec) as client:
            response = await client.post(url, headers=headers, json=payload)

        if response.status_code >= 400:
            logger.error("LLM API error %s: %s", response.status_code, response.text[:500])
            detail = _extract_api_error(response)
            if response.status_code == 401:
                raise LlmServiceError(
                    "401 Unauthorized: неверный или просроченный OPENROUTER_API_KEY. "
                    f"Создайте ключ на https://openrouter.ai/keys и перезапустите сервер. {detail}"
                )
            raise LlmServiceError(f"LLM API вернул {response.status_code}. {detail}")

        data = response.json()
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LlmServiceError("Неожиданный формат ответа LLM") from exc

        return _parse_llm_json(content)


def _extract_api_error(response: httpx.Response) -> str:
    try:
        body = response.json()
        err = body.get("error")
        if isinstance(err, dict):
            return str(err.get("message", ""))[:200]
        if isinstance(err, str):
            return err[:200]
    except Exception:
        pass
    return response.text[:200]


def _parse_llm_json(content: str) -> dict[str, Any]:
    text = content.strip()
    if text.startswith("```"):
        text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise LlmServiceError("LLM вернул невалидный JSON") from exc

    for key in ("excuse", "plausibility_score", "reason"):
        if key not in parsed:
            raise LlmServiceError(f"В ответе LLM нет поля {key}")

    score = int(parsed["plausibility_score"])
    parsed["plausibility_score"] = max(1, min(10, score))
    return parsed
