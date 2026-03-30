# AI Lead Research & Outreach Agent

An AI-powered tool that researches any company from their website URL and generates personalized cold outreach emails.

**Enter a URL → AI scrapes & analyzes the business → Get 3 ready-to-send emails**

## How It Works

1. **Web Scraping** — Uses Firecrawl to scrape the company's website (main page, about page, services page)
2. **AI Analysis** — Claude analyzes the content to identify the company's products, audience, and pain points
3. **Email Generation** — Generates 3 personalized outreach emails (initial, follow-up, break-up)

## Quick Start

```bash
# Clone and enter the project
git clone <repo-url>
cd ai-lead-agent

# Set up environment
cp .env.example .env
# Edit .env with your API keys

# Install dependencies
pip install -r requirements.txt

# Run the app
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000 in your browser.

## API Keys Required

- **ANTHROPIC_API_KEY** — Get from [console.anthropic.com](https://console.anthropic.com)
- **FIRECRAWL_API_KEY** — Get from [firecrawl.dev](https://firecrawl.dev)

## Deploy to Railway

1. Push to GitHub
2. Connect repo on [railway.app](https://railway.app)
3. Add environment variables (ANTHROPIC_API_KEY, FIRECRAWL_API_KEY)
4. Deploy — Railway auto-detects the Dockerfile

## Deploy to Render

1. Push to GitHub
2. Create new Web Service on [render.com](https://render.com)
3. Select Docker environment
4. Add environment variables
5. Deploy

## Tech Stack

- **Backend:** Python, FastAPI
- **AI:** Anthropic Claude (claude-sonnet-4-20250514)
- **Scraping:** Firecrawl API
- **Frontend:** HTML, Tailwind CSS, vanilla JavaScript

## API Endpoint

```
POST /api/research
Content-Type: application/json

{"url": "https://example.com"}
```

Returns company research data and 3 personalized emails as JSON.

---

Built by **Fahad Rashid** — AI Automation Consultant
