import logging

from app.smart_store.allowlist import EXCLUSION_KEYWORDS
from app.smart_store.long_term_memory import LongTermMemory
from app.smart_store.redactor import contains_sensitive, redact

logger = logging.getLogger(__name__)


def _violates_policy(memory_text: str) -> bool:
    """Return True if a stored memory contains excluded content."""
    lower = memory_text.lower()
    return (
        contains_sensitive(memory_text)
        or any(kw in lower for kw in EXCLUSION_KEYWORDS)
    )


async def extract_and_store(
    conversation_text: str,
    user_id: str,
    ltm: LongTermMemory,
) -> None:
    """Async 'Janitor' — redacts sensitive data, sends to Mem0 for
    extraction, then prunes anything that violates the exclusion policy."""
    try:
        cleaned = redact(conversation_text)
        ltm.store(conversation=cleaned, user_id=user_id)
        logger.info("Janitor: extracted memories for user %s", user_id)

        for mem in ltm.get_all(user_id=user_id):
            text = mem.get("memory", "")
            mem_id = mem.get("id")
            if mem_id and _violates_policy(text):
                ltm.delete(memory_id=mem_id)
                logger.warning(
                    "Janitor: pruned excluded memory %s for user %s",
                    mem_id,
                    user_id,
                )
    except Exception:
        logger.exception("Janitor: extraction failed for user %s", user_id)
