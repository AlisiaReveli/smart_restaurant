from fastapi import Request
from redis.asyncio import Redis

from app.core.intent_classifier import IntentClassifier
from app.core.working_memory import WorkingMemory
from app.smart_store.long_term_memory import LongTermMemory


def get_redis(request: Request) -> Redis:
    return request.app.state.redis


def get_working_memory(request: Request) -> WorkingMemory:
    return WorkingMemory(get_redis(request))


def get_long_term_memory(request: Request) -> LongTermMemory:
    return LongTermMemory(request.app.state.mem0)


def get_intent_classifier(request: Request) -> IntentClassifier:
    return request.app.state.intent_classifier
