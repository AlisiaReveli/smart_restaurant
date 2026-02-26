# Charl's Smart Restaurant Assistant — Summary

**Core Concept**
- AI-powered restaurant chatbot with two-tier memory system
- Remembers customer preferences, allergies, and habits across sessions
- Built with FastAPI backend, React frontend, and OpenAI GPT-4o-mini

**Two-Tier Memory System**
- **Working Memory (Notepad)**: Short-term conversation buffer in Redis, 10 exchanges, 1-hour TTL
- **Long-Term Memory (Locker)**: Persistent user facts in PostgreSQL with pgvector, survives across sessions

**Intent Classification**
- Dual-layer approach: Semantic Router (embedding-based) + Keyword Fallback
- 7 predefined intents: booking, menu, profile update, profile recall, FAQ, greeting, feedback
- Smart follow-up handling for short messages

**Retrieval Gate**
- Selective memory access - only opens long-term storage for relevant intents
- Intent-specific sub-queries for focused retrieval
- Skips vector search for greetings, FAQs, and feedback to reduce latency

**Security (Three Layers)**
- **Redactor**: Regex-based PII scrubbing on input/output (cards, SSNs, emails, phones)
- **Fact Extraction Prompt**: Restricts LLM to allowed categories only
- **Janitor Post-Pruning**: Background task that scans and deletes policy violations

**The Janitor**
- Runs after every response as background task
- Extracts facts via Mem0, prunes sensitive data
- Ensures compliance with security policy

**Tech Stack**
- Frontend: React 19 + Vite
- Backend: FastAPI (Python 3.12)
- Working Memory: Redis 7
- Long-Term Memory: Mem0 + pgvector on PostgreSQL 16
- LLM: OpenAI GPT-4o-mini
- Deployment: Docker Compose

**Quick Start**
- Copy `.env.example`, add OpenAI API key
- Run `docker-compose up --build`
- Access at `http://localhost:3000`