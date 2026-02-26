from contextlib import asynccontextmanager

import redis.asyncio as aioredis
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mem0 import Memory

from app.api.routes import chat, health, memory
from app.config import settings
from app.core.intent_classifier import IntentClassifier
from app.prompts.fact_extraction import CUSTOM_FACT_EXTRACTION_PROMPT
from app.utils.logging import setup_logging

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup — initialize shared resources
    app.state.redis = aioredis.from_url(
        settings.REDIS_URL, decode_responses=True
    )

    app.state.intent_classifier = IntentClassifier(
        openai_api_key=settings.OPENAI_API_KEY,
    )

    app.state.mem0 = Memory.from_config(
        {
            "vector_store": {
                "provider": "pgvector",
                "config": {
                    "host": settings.POSTGRES_HOST,
                    "port": settings.POSTGRES_PORT,
                    "user": settings.POSTGRES_USER,
                    "password": settings.POSTGRES_PASSWORD,
                    "dbname": settings.POSTGRES_DB,
                    "collection_name": "restaurant_memories",
                },
            },
            "llm": {
                "provider": "openai",
                "config": {
                    "model": settings.OPENAI_MODEL,
                    "api_key": settings.OPENAI_API_KEY,
                },
            },
            "custom_fact_extraction_prompt": CUSTOM_FACT_EXTRACTION_PROMPT,
            "version": "v1.1",
        }
    )

    yield

    # Shutdown — cleanup
    await app.state.redis.close()


app = FastAPI(
    title="Smart Restaurant Assistant",
    description="AI assistant with working memory (Redis) and long-term memory (Mem0)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/api")
app.include_router(memory.router, prefix="/api")
app.include_router(health.router, prefix="/api")
