const API_BASE = "http://localhost:8000/api";

export async function sendMessage(userId, sessionId, message) {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      user_id: userId,
      session_id: sessionId,
      message,
    }),
  });
  if (!res.ok) throw new Error(`Chat failed: ${res.status}`);
  return res.json();
}

export async function getMemories(userId) {
  const res = await fetch(`${API_BASE}/memory/${userId}`);
  if (!res.ok) throw new Error(`Fetch memories failed: ${res.status}`);
  return res.json();
}

export async function deleteMemory(userId, memoryId) {
  const res = await fetch(`${API_BASE}/memory/${userId}/${memoryId}`, {
    method: "DELETE",
  });
  if (!res.ok) throw new Error(`Delete failed: ${res.status}`);
  return res.json();
}

export async function deleteAllMemories(userId) {
  const res = await fetch(`${API_BASE}/memory/${userId}`, {
    method: "DELETE",
  });
  if (!res.ok) throw new Error(`Delete all failed: ${res.status}`);
  return res.json();
}
