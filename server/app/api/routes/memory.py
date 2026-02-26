from fastapi import APIRouter, Depends

from app.api.dependencies import get_long_term_memory, get_working_memory
from app.smart_store.long_term_memory import LongTermMemory
from app.core.working_memory import WorkingMemory
from app.models.schemas import DeleteMemoryResponse, MemoryEntry, UserMemoryResponse

router = APIRouter(tags=["memory"])


@router.get("/memory/{user_id}", response_model=UserMemoryResponse)
async def get_memories(
    user_id: str,
    ltm: LongTermMemory = Depends(get_long_term_memory),
):
    """'What do you know about me?' — surfaces the Locker contents."""
    raw = ltm.get_all(user_id=user_id)
    memories = [
        MemoryEntry(
            id=m.get("id", ""),
            memory=m.get("memory", ""),
            metadata=m.get("metadata"),
        )
        for m in raw
    ]
    return UserMemoryResponse(user_id=user_id, memories=memories)


@router.delete("/memory/{user_id}/{memory_id}", response_model=DeleteMemoryResponse)
async def forget_memory(
    user_id: str,
    memory_id: str,
    ltm: LongTermMemory = Depends(get_long_term_memory),
):
    """'Forget my seating preference.' — deletes a single memory."""
    ltm.delete(memory_id=memory_id)
    return DeleteMemoryResponse(status="deleted", memory_id=memory_id)


@router.delete("/memory/{user_id}")
async def forget_all(
    user_id: str,
    ltm: LongTermMemory = Depends(get_long_term_memory),
):
    """'Forget everything about me.' — wipes the Locker for this user."""
    ltm.delete_all(user_id=user_id)
    return {"status": "all_deleted", "user_id": user_id}


@router.delete("/session/{session_id}")
async def clear_session(
    session_id: str,
    wm: WorkingMemory = Depends(get_working_memory),
):
    """Clear working memory for a session (shred the Notepad)."""
    await wm.clear(session_id)
    return {"status": "session_cleared", "session_id": session_id}
