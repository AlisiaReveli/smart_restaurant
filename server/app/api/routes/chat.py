import logging

from fastapi import APIRouter, BackgroundTasks, Depends, Request

from app.api.dependencies import get_intent_classifier, get_long_term_memory, get_working_memory
from app.core.context_assembler import assemble_context
from app.core.intent_classifier import IntentClassifier, should_retrieve_profile
from app.core.llm_client import get_completion
from app.core.working_memory import WorkingMemory
from app.smart_store.janitor import extract_and_store
from app.smart_store.long_term_memory import LongTermMemory
from app.smart_store.redactor import redact
from app.models.schemas import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(
    req: ChatRequest,
    background_tasks: BackgroundTasks,
    wm: WorkingMemory = Depends(get_working_memory),
    ltm: LongTermMemory = Depends(get_long_term_memory),
    classifier: IntentClassifier = Depends(get_intent_classifier),
):
    # Security gate — strip sensitive data before it reaches the LLM
    safe_message = redact(req.message)

    # Step 1: Check the Notepad (working memory)
    history = await wm.get_history(req.session_id)

    # Step 1b: Retrieval Gate — only open the Locker when intent needs it
    intents = classifier.classify(safe_message, history=history)
    logger.info(
        "Intents classified as: %s for user %s",
        {i.value for i in intents},
        req.user_id,
    )

    profile = None
    if should_retrieve_profile(intents):
        profile = ltm.retrieve_for_intents(intents=intents, user_id=req.user_id)
        logger.info("Retrieved %d memories for user %s", len(profile), req.user_id)

    # Step 2: Assemble the Briefing
    messages = assemble_context(
        user_message=safe_message,
        working_history=history,
        user_profile=profile,
    )

    # Step 3: Get LLM Response
    reply = await get_completion(messages)

    # Security gate — strip sensitive data from the LLM output
    reply = redact(reply)

    # Update the Notepad with this exchange
    await wm.append(req.session_id, "user", safe_message)
    await wm.append(req.session_id, "assistant", reply)

    # Step 4: The Janitor — async extraction (non-blocking)
    transcript = f"User: {safe_message}\nAssistant: {reply}"
    background_tasks.add_task(
        extract_and_store,
        conversation_text=transcript,
        user_id=req.user_id,
        ltm=ltm,
    )

    return ChatResponse(reply=reply, session_id=req.session_id)
