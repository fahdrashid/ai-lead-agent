import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv

from .models import ResearchRequest, ResearchResponse
from .scraper import scrape_website, normalize_url
from .analyzer import analyze_company, generate_emails

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("AI Lead Research Agent is starting up...")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="AI Lead Research & Outreach Agent",
    description="Enter a company URL to get AI-powered research and personalized outreach emails.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/research", response_model=ResearchResponse)
async def research_company(request: ResearchRequest):
    """
    Research a company by URL: scrape website, analyze with AI, generate outreach emails.
    """
    url = normalize_url(request.url)
    logger.info(f"Starting research for: {url}")

    # Step 1: Scrape
    try:
        scraped_pages = scrape_website(url)
        logger.info(f"Scraped {len(scraped_pages)} pages successfully")
    except RuntimeError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Scraping error: {e}")
        raise HTTPException(
            status_code=502,
            detail=f"Failed to scrape website: {str(e)}",
        )

    # Step 2: Analyze
    try:
        research = analyze_company(scraped_pages, url)
        logger.info(f"Analysis complete for: {research.company_name}")
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(
            status_code=502,
            detail=f"AI analysis failed: {str(e)}",
        )

    # Step 3: Generate emails
    try:
        emails = generate_emails(research)
        logger.info(f"Generated {len(emails)} emails")
    except Exception as e:
        logger.error(f"Email generation error: {e}")
        raise HTTPException(
            status_code=502,
            detail=f"Email generation failed: {str(e)}",
        )

    return ResearchResponse(research=research, emails=emails)


# Serve frontend
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def serve_frontend():
    return FileResponse("static/index.html")
