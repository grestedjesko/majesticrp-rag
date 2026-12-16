import json
import logging
import os
from time import perf_counter
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Lock

import requests
from fastapi import FastAPI, HTTPException, Header
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from . import rag

ROOT = Path(__file__).resolve().parents[1]
lock = Lock()
config = Path(__file__).with_name("context.json")

def context_mode():
    mode = json.loads(config.read_text())['mode'] if config.exists() else 'C'
    if mode not in ('A','B','C'):
        raise ValueError('Некорректный context.json')
    return mode

def warmup():
    # Только локальные модели. retrieve() может обратиться к OpenRouter.
    question = 'Какой лимит скорости в городе?'
    start = perf_counter()
    candidates = rag.my_hybrid_search(question)
    searched = perf_counter()
    if not rag.rerank(question, candidates, final_k=rag.FINAL_K):
        raise RuntimeError('Прогрев не вернул кандидатов')
    logging.getLogger('uvicorn.error').info(
        'Прогрев завершён. FRIDA + BM25 %.2f с, реранкер %.2f с',
        searched - start, perf_counter() - searched,
    )


@asynccontextmanager
async def lifespan(app):
    rag.setup(ROOT / "data")
    warmup()
    yield

app = FastAPI(title='Majestic RP • RAG', lifespan=lifespan)

class Question(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=600)

@app.get('/api/info')
def info():
    return dict(model=rag.LLM_MODEL, needs_key=not bool(os.getenv("OPENROUTER_API_KEY")),
                chunks=len(rag.my_chunks), documents=len({r['source'] for r in rag.my_chunks}))

@app.post('/api/ask')
def ask(body: Question, authorization: str | None = Header(default=None)):
    key = os.getenv('OPENROUTER_API_KEY') or (authorization or '').removeprefix('Bearer ').strip()
    if not key:
        raise HTTPException(401, 'Для генерации нужен ключ OpenRouter.')
    token = rag.request_key.set(key)
    try:
        with lock:
            return rag.ask(body.question, context_mode())
    except requests.HTTPError as error:
        status = error.response.status_code
        detail = {401:'Проверьте ключ OpenRouter.', 402:'Недостаточно средств на балансе OpenRouter.',
                  429:'Слишком много запросов. Попробуйте позже.'}
        raise HTTPException(status if status in detail else 502,
                            detail.get(status, 'Ошибка OpenRouter. Проверьте доступ к модели.')) from error
    except (requests.RequestException, KeyError, IndexError, ValueError) as error:
        raise HTTPException(502, 'Не удалось получить ответ модели. Проверьте подключение и настройки сервера.') from error
    finally:
        rag.request_key.reset(token)

if (ROOT/'web/dist/index.html').exists():
    app.mount('/', StaticFiles(directory=ROOT/'web/dist', html=True))
