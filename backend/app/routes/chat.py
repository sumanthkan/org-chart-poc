from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, Dict, Any

from ..database import get_db
from ..services.llm_agent import _run_agent

router = APIRouter()

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    answer: str
    render_type: str
    data: Dict[str, Any]

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest, db: Session = Depends(get_db)):
    """Receives a message, routes via Gemini LLM + MCP tool calling, returns UI instructions."""
    try:
        # Pass the DB session to handle fallback if LLM is down
        result = await _run_agent(req.message, req.session_id, db)
    except Exception as e:
        # Ultimate catch-all
        result = {"answer": f"Agent error: {str(e)[:300]}", "render_type": "text", "data": {}}
    
    return ChatResponse(
        answer=result["answer"],
        render_type=result["render_type"],
        data=result["data"]
    )
