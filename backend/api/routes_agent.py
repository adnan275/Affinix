from fastapi import APIRouter
from typing import List, Dict, Any, Optional
from backend.models.schemas import AgentChatRequest, AgentChatResponse
from backend.agent.orchestrator import AgentOrchestrator
from backend.agent.memory import MemoryManager

router = APIRouter(prefix="/api/agent", tags=["Agent"])

@router.post("/chat", response_model=AgentChatResponse)
def chat_with_agent(payload: AgentChatRequest):
    orchestrator = AgentOrchestrator(candidate_id=payload.candidate_id)
    response = orchestrator.process_message(
        session_id=payload.session_id,
        user_message=payload.message
    )
    return response

@router.get("/memory/{candidate_id}")
def get_candidate_memories(candidate_id: str):
    mem = MemoryManager(candidate_id=candidate_id)
    return {
        "candidate_id": candidate_id,
        "memories": mem.get_memories(),
        "profile": mem.get_candidate_profile()
    }
