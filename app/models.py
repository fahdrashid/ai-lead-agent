from pydantic import BaseModel, HttpUrl
from typing import Optional


class ResearchRequest(BaseModel):
    url: str


class Email(BaseModel):
    subject: str
    body: str
    email_type: str  # "initial", "follow_up", "break_up"


class CompanyResearch(BaseModel):
    company_name: str
    description: str
    industry: str
    products_services: list[str]
    target_audience: str
    pain_points: list[str]
    company_size_estimate: str
    website_url: str


class ResearchResponse(BaseModel):
    research: CompanyResearch
    emails: list[Email]
