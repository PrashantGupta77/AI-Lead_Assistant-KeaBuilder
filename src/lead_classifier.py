from src.models import LeadInput

REQUIRED_FIELDS = ["name", "email", "phone", "business_type", "budget", "message"]


def is_blank(value: str | None) -> bool:
    return value is None or not str(value).strip()


def parse_budget_score(budget: str | None) -> int:
    if is_blank(budget):
        return 0

    text = budget.lower().replace(",", "").replace("₹", "").replace("$", "").strip()

    number = ""
    for char in text:
        if char.isdigit():
            number += char

    amount = int(number) if number else 0

    if amount >= 50000:
        return 25
    if amount >= 20000:
        return 18
    if amount >= 5000:
        return 10

    if any(word in text for word in ["high", "premium", "enterprise"]):
        return 20

    return 5


def timeline_score(timeline: str | None) -> int:
    if is_blank(timeline):
        return 0

    text = timeline.lower().strip()

    if any(word in text for word in ["immediately", "urgent", "today", "this week", "asap", "now"]):
        return 25

    if any(word in text for word in ["this month", "soon", "2 weeks", "30 days"]):
        return 18

    if "next month" in text:
        return 10

    if any(word in text for word in ["later", "next quarter", "not sure"]):
        return 5

    return 8


def message_intent_score(message: str | None) -> int:
    if is_blank(message):
        return 0

    text = message.lower().strip()

    high_intent = [
        "book a call",
        "schedule a call",
        "need urgently",
        "want to start",
        "ready to buy",
        "launch this week",
        "start immediately",
        "pricing",
        "demo"
    ]

    medium_intent = [
        "interested",
        "exploring",
        "learn",
        "information",
        "details",
        "options",
        "funnel",
        "courses",
        "personal brand"
    ]

    score = 0

    if any(word in text for word in high_intent):
        score += 25
    elif any(word in text for word in medium_intent):
        score += 15

    if len(text.split()) >= 10:
        score += 5

    return min(score, 30)


def contact_score(lead: LeadInput) -> int:
    score = 0

    if not is_blank(lead.name):
        score += 5

    if not is_blank(lead.email):
        score += 8

    if not is_blank(lead.phone):
        score += 7

    return score


def find_missing_fields(lead: LeadInput) -> list[str]:
    missing_fields = []

    for field in REQUIRED_FIELDS:
        value = getattr(lead, field)

        if is_blank(value):
            missing_fields.append(field)

    return missing_fields


def find_unclear_fields(lead: LeadInput) -> list[str]:
    unclear_fields = []

    unclear_phrases = [
        "not sure",
        "maybe",
        "just checking",
        "idk",
        "don't know",
        "dont know",
        "no idea",
        "confused"
    ]

    fields_to_check = ["budget", "timeline", "message"]

    for field in fields_to_check:
        value = getattr(lead, field)

        if not is_blank(value):
            text = value.lower().strip()

            if any(phrase in text for phrase in unclear_phrases):
                unclear_fields.append(field)

    return unclear_fields


def classify_lead(lead: LeadInput) -> dict:
    missing_fields = find_missing_fields(lead)
    unclear_fields = find_unclear_fields(lead)

    score = 0

    score += parse_budget_score(lead.budget)
    score += timeline_score(lead.timeline)
    score += message_intent_score(lead.message)
    score += contact_score(lead)

    if not is_blank(lead.business_type):
        score += 10

    score -= len(missing_fields) * 10
    score -= len(unclear_fields) * 5

    score = max(0, min(score, 100))

    if score >= 75 and not missing_fields and not unclear_fields:
        status = "hot"
        action = "sales_call"
    elif score >= 40:
        status = "warm"
        action = "nurture_email"
    else:
        status = "cold"
        action = "request_more_info"

    reasoning = (
        f"Lead scored {score}/100 based on budget, timeline, message intent, "
        f"contact completeness, and business relevance."
    )

    return {
        "lead_score": score,
        "lead_status": status,
        "missing_fields": missing_fields,
        "unclear_fields": unclear_fields,
        "reasoning": reasoning,
        "recommended_action": action
    }