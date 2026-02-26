from app.config import settings
from app.prompts.chat_system import SYSTEM_TEMPLATE


def assemble_context(
    user_message: str,
    working_history: list[dict],
    user_profile: list[dict] | None,
) -> list[dict]:
    profile_section = ""
    if user_profile:
        facts = "; ".join(
            m.get("memory", str(m)) for m in user_profile if m.get("memory")
        )
        if facts:
            profile_section = f"Known facts about this customer: {facts}"

    messages: list[dict] = [
        {
            "role": "system",
            "content": SYSTEM_TEMPLATE.format(
                restaurant_name=settings.RESTAURANT_NAME,
                profile_section=profile_section,
            ),
        }
    ]

    for turn in working_history:
        messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({"role": "user", "content": user_message})
    return messages
