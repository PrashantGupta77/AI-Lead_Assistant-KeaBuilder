from typing import Optional, List, Literal
from pydantic import BaseModel, Field

LeadStatus = Literal["hot", "warm", "cold"]
ResponseSource = Literal["llm", "fallback"]


class LeadInput(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    business_type: Optional[str] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None
    message: Optional[str] = None
    source: Optional[str] = Field(default="KeaBuilder Form")


class LeadOutput(BaseModel):
    lead_score: int
    lead_status: LeadStatus
    missing_fields: List[str]
    unclear_fields: List[str]
    reasoning: str
    personalized_response: str
    recommended_action: str
    response_source: ResponseSource