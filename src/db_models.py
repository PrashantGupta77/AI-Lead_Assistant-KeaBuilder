from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime

from src.database import Base


class LeadHistory(Base):
    __tablename__ = "lead_history"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    business_type = Column(String, nullable=True)
    source = Column(String, nullable=True)

    lead_score = Column(Integer, nullable=False)
    lead_status = Column(String, nullable=False)
    recommended_action = Column(String, nullable=False)

    input_json = Column(Text, nullable=False)
    output_json = Column(Text, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)