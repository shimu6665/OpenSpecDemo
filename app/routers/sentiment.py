from fastapi import APIRouter

from app.schemas import SentimentRequest, SentimentResponse
from app.sentiment import analyze

router = APIRouter(prefix="/sentiment", tags=["sentiment"])


@router.post("/analyze", response_model=SentimentResponse)
def analyze_text(payload: SentimentRequest) -> SentimentResponse:
    result = analyze(payload.text)
    return SentimentResponse(label=result.label, score=result.score)
