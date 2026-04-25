import json
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from src.models import LeadInput, LeadOutput
from src.lead_classifier import classify_lead
from src.ai_provider import AIProviderRouter

from src.database import Base, engine, SessionLocal
from src.repository import save_lead_history, get_recent_leads

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="KeaBuilder AI Lead Assistant",
    description="AI workflow for lead classification and personalized response generation.",
    version="4.1.0"
)

ai_router = AIProviderRouter()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@app.get("/")
def health_check():
    return {
        "status": "ok",
        "message": "KeaBuilder AI Lead Assistant is running"
    }


@app.post("/process-lead", response_model=LeadOutput)
def process_lead(
    lead: LeadInput,
    db: Session = Depends(get_db)
):
    classification = ai_router.classify_lead(
        lead=lead,
        fallback_classifier=classify_lead
    )

    personalized_response, response_source = ai_router.generate_response(
        lead=lead,
        classification=classification
    )

    output = {
        **classification,
        "personalized_response": personalized_response,
        "response_source": response_source
    }

    validated_output = LeadOutput(**output).model_dump()

    save_lead_history(db, lead, validated_output)

    return validated_output


@app.get("/leads/history")
def leads_history(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    records = get_recent_leads(db, limit)

    return [
        {
            "id": record.id,
            "name": record.name,
            "email": record.email,
            "phone": record.phone,
            "business_type": record.business_type,
            "lead_score": record.lead_score,
            "lead_status": record.lead_status,
            "recommended_action": record.recommended_action,
            "created_at": record.created_at,
            "output": json.loads(record.output_json)
        }
        for record in records
    ]