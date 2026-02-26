import logging
from enum import Enum

from semantic_router import Route
from semantic_router.encoders import OpenAIEncoder
from semantic_router.routers import SemanticRouter

logger = logging.getLogger(__name__)


class Intent(Enum):
    BOOKING = "booking"
    MENU_INQUIRY = "menu_inquiry"
    PROFILE_UPDATE = "profile_update"
    PROFILE_RECALL = "profile_recall"
    FAQ = "faq"
    GREETING = "greeting"
    FEEDBACK = "feedback"


NEEDS_PROFILE = {
    Intent.BOOKING,
    Intent.MENU_INQUIRY,
    Intent.PROFILE_UPDATE,
    Intent.PROFILE_RECALL,
}

INTENT_KEYWORDS: dict[Intent, set[str]] = {
    Intent.BOOKING: {
        "reservation", "book", "reserve", "table", "booking", "cancel my booking",
    },
    Intent.PROFILE_RECALL: {
        "remember", "recall", "know about me", "my allergies",
        "my preferences", "what do you know",
    },
    Intent.PROFILE_UPDATE: {
        "allergic", "allergy", "i prefer", "vegetarian", "vegan",
        "halal", "kosher", "intolerant",
    },
    Intent.MENU_INQUIRY: {
        "menu", "dish", "dishes", "specials", "recommend",
    },
}

SHORT_MESSAGE_THRESHOLD = 4

ROUTES = [
    Route(
        name=Intent.BOOKING.value,
        utterances=[
            "I'd like to book a table",
            "reserve a table for 4 tonight",
            "can I get a booth for Friday?",
            "change my reservation to Saturday",
            "cancel my booking",
            "table for two tomorrow at 8",
            "do you have availability this weekend?",
            "I need a reservation for a party of 6",
            "can I reserve a patio seat?",
        ],
    ),
    Route(
        name=Intent.MENU_INQUIRY.value,
        utterances=[
            "what's on the menu?",
            "do you have vegan options?",
            "any gluten-free dishes?",
            "what do you recommend?",
            "what are today's specials?",
            "do you serve halal food?",
            "is there anything kosher on the menu?",
            "what vegetarian dishes do you have?",
            "can I see the dessert menu?",
            "what soups do you have?",
        ],
    ),
    Route(
        name=Intent.PROFILE_UPDATE.value,
        utterances=[
            "I'm allergic to pepper",
            "remember that I prefer window seats",
            "my name is Sarah",
            "I'm vegetarian",
            "we're usually a party of 4",
            "I don't eat pork",
            "I hate cilantro",
            "please note I'm lactose intolerant",
            "I prefer quiet tables",
            "my favorite dish is the pasta",
        ],
    ),
    Route(
        name=Intent.PROFILE_RECALL.value,
        utterances=[
            "do you know my allergies?",
            "what do you remember about me?",
            "do you know my preferences?",
            "what's my usual order?",
            "do you know my name?",
            "what info do you have about me?",
            "do you remember what I like?",
            "any food I should avoid?",
            "what did I tell you before?",
            "do you recall my dietary restrictions?",
        ],
    ),
    Route(
        name=Intent.FAQ.value,
        utterances=[
            "what are your hours?",
            "where are you located?",
            "is there parking nearby?",
            "do you have wifi?",
            "what's the phone number?",
            "how do I get there?",
            "are you open on Sundays?",
            "do you accept credit cards?",
        ],
    ),
    Route(
        name=Intent.GREETING.value,
        utterances=[
            "hi",
            "hello",
            "hey there",
            "good morning",
            "good evening",
            "howdy",
            "what's up",
        ],
    ),
    Route(
        name=Intent.FEEDBACK.value,
        utterances=[
            "the food was amazing",
            "I had a terrible experience",
            "great service last time",
            "I want to leave a complaint",
            "everything was perfect",
            "the waiter was rude",
            "I'd like to give feedback",
        ],
    ),
]


class IntentClassifier:
    def __init__(self, openai_api_key: str):
        encoder = OpenAIEncoder(
            name="text-embedding-3-small",
            openai_api_key=openai_api_key,
        )
        self._router = SemanticRouter(
            encoder=encoder,
            routes=ROUTES,
            auto_sync="local",
        )
        logger.info(
            "Semantic intent classifier initialized with %d routes", len(ROUTES)
        )

    def classify(
        self, message: str, history: list[dict] | None = None,
    ) -> set[Intent]:
        contextual_message = self._build_contextual_message(message, history)
        result = self._router(contextual_message)

        intents: set[Intent] = set()
        if result.name:
            try:
                intents.add(Intent(result.name))
            except ValueError:
                pass

        intents.update(self._keyword_intents(message))
        return intents or {Intent.FAQ}

    @staticmethod
    def _build_contextual_message(
        message: str, history: list[dict] | None,
    ) -> str:
        """For short follow-up messages, prepend the last assistant turn so
        the semantic router can understand the conversational context."""
        if history and len(message.split()) < SHORT_MESSAGE_THRESHOLD:
            last_assistant = next(
                (
                    t["content"]
                    for t in reversed(history)
                    if t["role"] == "assistant"
                ),
                None,
            )
            if last_assistant:
                return f"{last_assistant}\nCustomer replied: {message}"
        return message

    @staticmethod
    def _keyword_intents(message: str) -> set[Intent]:
        """Catch additional intents the semantic router might miss in
        compound messages (e.g. 'reserve a table, do you know my allergies')."""
        lower = message.lower()
        found: set[Intent] = set()
        for intent, keywords in INTENT_KEYWORDS.items():
            if any(kw in lower for kw in keywords):
                found.add(intent)
        return found


def should_retrieve_profile(intents: set[Intent]) -> bool:
    return bool(intents & NEEDS_PROFILE)
