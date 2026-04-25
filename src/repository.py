import json
from sqlalchemy.orm import Session

from src.db_models import LeadHistory


def save_lead_history(db: Session, lead, output: dict):
    record = LeadHistory(
        name=lead.name,
        email=lead.email,
        phone=lead.phone,
        business_type=lead.business_type,
        source=lead.source,

        lead_score=output["lead_score"],
        lead_status=output["lead_status"],
        recommended_action=output["recommended_action"],

        input_json=lead.model_dump_json(),
        output_json=json.dumps(output, ensure_ascii=False)
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


def get_recent_leads(db: Session, limit: int = 20):
    return (
        db.query(LeadHistory)
        .order_by(LeadHistory.created_at.desc())
        .limit(limit)
        .all()
    )