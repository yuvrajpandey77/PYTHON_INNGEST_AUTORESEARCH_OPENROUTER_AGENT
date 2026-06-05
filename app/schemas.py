from pydantic import BaseModel, Field

class ResearchRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    objective: str = Field(
        default="Produce a detailed, practical research brief."
    )
    max_rounds: int = Field(default=3, ge=1, le=10)

    