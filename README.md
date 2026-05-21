# Генератор отмазок Pro™

Одностраничный сервис: выбор ситуации → LLM генерирует отмазку → рейтинг правдоподобности → копирование в буфер.

## Стек

- **Backend:** FastAPI, httpx, pydantic-settings
- **LLM:** OpenRouter (OpenAI-compatible), `gpt-4o-mini`
- **Frontend:** vanilla HTML/CSS/JS (без сборщика)

## Архитектура

```text
static/          → UI
app/routers/     → HTTP API
app/services/    → LLM-клиент (изолирован от роутов)
app/config.py    → env, без секретов в коде
```

## Быстрый старт

```bash
cd excuse-generator
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Впишите OPENROUTER_API_KEY в .env
python -m app.main
```

Откройте: http://localhost:8080

## API

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/health` | Проверка сервиса |
| GET | `/api/situations` | Список ситуаций |
| POST | `/api/excuse` | `{ "situation": "late_work", "context": "..." }` |

## Docker

```bash
docker build -t excuse-generator .
docker run -p 8080:8080 --env-file .env excuse-generator
```

## Деплой

Railway / Render / Fly.io: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`  
Переменная окружения: `OPENROUTER_API_KEY`.
