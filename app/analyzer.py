import os
import json
import logging
from anthropic import Anthropic
from .models import CompanyResearch, Email

logger = logging.getLogger(__name__)

MODEL = "claude-sonnet-4-20250514"


def _get_client() -> Anthropic:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable is not set")
    return Anthropic(api_key=api_key)


def analyze_company(scraped_pages: dict[str, str], url: str) -> CompanyResearch:
    """Use Claude to analyze scraped website content and extract company info."""
    client = _get_client()

    combined_content = ""
    for label, content in scraped_pages.items():
        combined_content += f"\n\n--- PAGE: {label.upper()} ---\n\n{content}"

    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        messages=[
            {
                "role": "user",
                "content": f"""Analyze this company's website content and extract structured information.

Website URL: {url}

{combined_content}

Return a JSON object with exactly these fields:
{{
  "company_name": "The company's name",
  "description": "What they do in 1-2 sentences",
  "industry": "Their industry/sector",
  "products_services": ["List", "of", "key", "products", "or", "services"],
  "target_audience": "Who their customers are",
  "pain_points": ["3-5 potential business pain points this company likely faces based on their industry, size, and offerings. Think about operational challenges, growth bottlenecks, competitive pressures, and technology gaps."],
  "company_size_estimate": "Estimate: startup / small business / mid-market / enterprise — with brief reasoning"
}}

Be specific and insightful. The pain points should demonstrate deep business understanding, not generic observations. Reference specific things from their website where possible.

Return ONLY valid JSON, no markdown fences or extra text.""",
            }
        ],
    )

    text = response.content[0].text.strip()
    # Strip markdown fences if present
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

    data = json.loads(text)
    data["website_url"] = url

    return CompanyResearch(**data)


def generate_emails(research: CompanyResearch) -> list[Email]:
    """Use Claude to generate 3 personalized cold outreach emails."""
    client = _get_client()

    research_context = f"""Company: {research.company_name}
Industry: {research.industry}
Description: {research.description}
Products/Services: {', '.join(research.products_services)}
Target Audience: {research.target_audience}
Pain Points: {'; '.join(research.pain_points)}
Company Size: {research.company_size_estimate}
Website: {research.website_url}"""

    response = client.messages.create(
        model=MODEL,
        max_tokens=3000,
        messages=[
            {
                "role": "user",
                "content": f"""You are a world-class B2B sales copywriter. Write 3 cold outreach emails to this company from an AI automation consultant who helps businesses streamline operations with custom AI solutions.

{research_context}

Write these 3 emails:

1. **Initial Outreach** — Short (3-4 sentences max in the body). Curiosity-driven. Reference something specific from their website that AI could improve. Don't pitch yet — just open the door.

2. **Value-Add Follow-up** — Share a specific, actionable insight about their business that demonstrates expertise. Mention a concrete AI use case relevant to their pain points. Include a soft CTA.

3. **Break-up Email** — Last chance tone. Brief, direct. Create gentle urgency. Mention a competitor advantage or industry trend they might miss out on.

Rules:
- Sound human. No corporate buzzwords. Write like a real person, not a marketer.
- Guess the recipient's likely title based on company type (e.g., "Founder", "Head of Operations", "VP of Marketing") and address them naturally.
- Reference SPECIFIC details from their website — not generic stuff that could apply to anyone.
- Keep subject lines under 50 characters and intriguing.
- Each email body should be under 150 words.

Return as a JSON array with exactly 3 objects:
[
  {{
    "subject": "Subject line",
    "body": "Full email body with greeting and sign-off",
    "email_type": "initial"
  }},
  {{
    "subject": "Subject line",
    "body": "Full email body",
    "email_type": "follow_up"
  }},
  {{
    "subject": "Subject line",
    "body": "Full email body",
    "email_type": "break_up"
  }}
]

Return ONLY valid JSON, no markdown fences or extra text.""",
            }
        ],
    )

    text = response.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

    emails_data = json.loads(text)
    return [Email(**e) for e in emails_data]
