import os
import json
from dotenv import load_dotenv
from groq import Groq

from src.models import LeadOutput

load_dotenv()


class RuleBasedFallbackProvider:
    def generate_response(self, lead, classification):
        name = lead.name.strip() if lead.name and lead.name.strip() else "there"
        business_type = (
            lead.business_type.strip()
            if lead.business_type and lead.business_type.strip()
            else "your business"
        )

        status = classification["lead_status"]
        missing_fields = classification["missing_fields"]
        unclear_fields = classification["unclear_fields"]

        if missing_fields:
            missing_text = ", ".join(missing_fields)

            return (
                f"Hi {name}, thanks for reaching out to KeaBuilder. "
                f"I’d be happy to help with {business_type}. "
                f"Before suggesting the next step, could you please share the missing "
                f"details: {missing_text}? Once I have this information, I can guide "
                f"you with a more useful recommendation."
            )

        if unclear_fields:
            unclear_text = ", ".join(unclear_fields)

            return (
                f"Hi {name}, thanks for sharing your details with KeaBuilder. "
                f"Your requirement for {business_type} looks interesting. "
                f"Could you please clarify these details: {unclear_text}? "
                f"That will help us suggest the right funnel and automation approach."
            )

        if status == "hot":
            return (
                f"Hi {name}, thanks for sharing your details with KeaBuilder. "
                f"Your requirement for {business_type} looks like a strong fit. "
                f"Since you seem ready to move forward, the best next step would be "
                f"a short discovery call to understand your funnel goals, lead flow, "
                f"and automation needs."
            )

        if status == "warm":
            return (
                f"Hi {name}, thanks for your interest in KeaBuilder. "
                f"Your plan around {business_type} sounds promising. "
                f"A good next step would be to review a few suitable funnel options "
                f"and decide what fits your goals, budget, and timeline best."
            )

        return (
            f"Hi {name}, thanks for contacting KeaBuilder. "
            f"I’d love to understand your requirement better so we can recommend "
            f"the right solution for {business_type}. Could you share your main goal, "
            f"timeline, and approximate budget?"
        )


class GroqResponseProvider:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        self.client = Groq(api_key=api_key) if api_key else None

    def is_configured(self):
        return self.client is not None

    def generate_response(self, lead, classification):
        prompt = f"""
You are a helpful SaaS sales assistant inside KeaBuilder.

KeaBuilder helps businesses build funnels, capture leads, and automate follow-ups.

Lead:
{lead.model_dump_json(indent=2)}

Classification:
{json.dumps(classification, indent=2)}

Write exactly one personalized response for this lead.

Rules:
- Keep it professional, warm, and human.
- Write only the final response.
- Do not explain your answer.
- Do not say "let me rephrase".
- Do not include a subject line.
- Do not include "Best regards".
- Do not include "[Your Name]".
- Do not repeat the greeting.
- Do not mention the internal lead score.
- If lead_status is hot, suggest a short discovery call.
- If lead_status is warm, suggest helpful next steps.
- If lead_status is cold, ask for more information.
- Keep response between 60 and 90 words.
"""

        completion = self.client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You write concise, professional SaaS sales replies. "
                        "Return only the final customer-facing message."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.4,
            max_tokens=130
        )

        return completion.choices[0].message.content.strip()


class AIProviderRouter:
    def __init__(self):
        self.groq_provider = GroqResponseProvider()
        self.fallback_provider = RuleBasedFallbackProvider()

    def classify_lead(self, lead, fallback_classifier):
        classification = fallback_classifier(lead)

        LeadOutput(
            **classification,
            personalized_response="",
            response_source="fallback"
        )

        return classification

    def generate_response(self, lead, classification):
        try:
            should_use_llm = (
                self.groq_provider.is_configured()
                and not classification["missing_fields"]
                and not classification["unclear_fields"]
            )

            if should_use_llm:
                response = self.groq_provider.generate_response(
                    lead=lead,
                    classification=classification
                )
                return response, "llm"

        except Exception as error:
            print("Groq response generation failed:", error)

        response = self.fallback_provider.generate_response(
            lead=lead,
            classification=classification
        )
        return response, "fallback"