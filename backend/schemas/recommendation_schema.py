from pydantic import BaseModel


class RecommendationCreate(BaseModel):
    query: str


class RecommendationResponse(BaseModel):
    recommendation: str