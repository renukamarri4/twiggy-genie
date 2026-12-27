
import traceback

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field

from app.security.dependencies import get_current_user
from app.services.genie_agent import GenieAgent


router = APIRouter(
    prefix="/api/agent",
    tags=["Genie AI Agent"]
)

agent = GenieAgent()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[dict] = Field(default_factory=list)


class ChatResponse(BaseModel):
    response: str


@router.post("/chat", response_model=ChatResponse)
async def chat_with_genie(
    data: ChatRequest,
    authorization: str = Header(...),
    user=Depends(get_current_user),
):
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication header."
        )

    token = authorization.split(" ", 1)[1].strip()

    try:
        answer = await agent.chat(
            message=data.message,
            token=token,
            history=data.history
        )

        return ChatResponse(response=answer)

    except Exception:
        print("\n========== GENIE AGENT ERROR ==========")
        traceback.print_exc()
        print("=======================================\n")

        raise HTTPException(
            status_code=500,
            detail="Genie could not process your request. Please try again."
        )
