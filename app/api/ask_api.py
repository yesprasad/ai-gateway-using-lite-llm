from fastapi import APIRouter
from pydantic import BaseModel
from fastapi import HTTPException
from gateway.llm_client import call_model
from app.core.config import settings

ask_router = APIRouter()


class AskRequestModel(BaseModel):
    question: str
    model_alias: str | None = None
    domain: str | None = None

class AskResponseModel(BaseModel):
    success: bool
    answer: str
    model_alias: str
    domain: str | None = None  # Optional[str] = None


@ask_router.post("/ask", response_model=AskResponseModel)
async def handle_ask(request: AskRequestModel):
    user_question = request.question
    if not user_question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    # send the request to lite llm proxy and get the answer
    try:
        llmresponse = await call_model(user_question)
        return AskResponseModel(
            success=True, answer=llmresponse, model_alias=settings.model_alias, domain=request.domain
        )
    except HTTPException:
        raise
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"LLM Gateway Error: {str(err)}")
