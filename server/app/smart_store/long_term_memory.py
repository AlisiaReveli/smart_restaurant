from __future__ import annotations

from mem0 import Memory

from app.config import settings
from app.core.intent_classifier import Intent


INTENT_QUERIES: dict[Intent, list[str]] = {
    Intent.BOOKING: [
        "party size seating preference special requests",
        "allergies dietary restrictions",
    ],
    Intent.PROFILE_RECALL: [
        "allergies dietary restrictions",
        "preferences favorite dishes drinks",
        "name party size seating",
    ],
    Intent.MENU_INQUIRY: [
        "allergies dietary restrictions",
        "favorite dishes drinks",
    ],
    Intent.PROFILE_UPDATE: [
        "allergies dietary restrictions preferences",
    ],
}


class LongTermMemory:
    """The 'Locker' — persistent user facts powered by Mem0 + Postgres."""

    def __init__(self, mem0: Memory):
        self.mem0 = mem0
        self.threshold = settings.SIMILARITY_THRESHOLD

    def retrieve(self, query: str, user_id: str) -> list[dict]:
        results = self.mem0.search(query=query, user_id=user_id, limit=10)
        if isinstance(results, dict) and "results" in results:
            results = results["results"]
        return [r for r in results if r.get("score", 0) >= self.threshold]

    def retrieve_for_intents(
        self, intents: set[Intent], user_id: str,
    ) -> list[dict]:
        """Run focused sub-queries for each intent and deduplicate."""
        queries: list[str] = []
        for intent in intents:
            queries.extend(INTENT_QUERIES.get(intent, []))

        if not queries:
            return []

        seen_ids: set[str] = set()
        results: list[dict] = []
        for q in dict.fromkeys(queries):
            for hit in self.retrieve(query=q, user_id=user_id):
                mid = hit.get("id", hit.get("memory", ""))
                if mid not in seen_ids:
                    seen_ids.add(mid)
                    results.append(hit)
        return results

    def get_all(self, user_id: str) -> list[dict]:
        result = self.mem0.get_all(user_id=user_id)
        if isinstance(result, dict) and "results" in result:
            return result["results"]
        return result

    def store(self, conversation: str, user_id: str):
        self.mem0.add(conversation, user_id=user_id)

    def delete(self, memory_id: str):
        self.mem0.delete(memory_id=memory_id)

    def delete_all(self, user_id: str):
        self.mem0.delete_all(user_id=user_id)
