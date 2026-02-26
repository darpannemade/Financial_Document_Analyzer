# Financial Document Analyzer

Upload a financial PDF, ask a question, get a structured breakdown. Built with CrewAI and FastAPI.

Wrote this for a debug assignment — the original codebase had 27 bugs across 5 files, a mix of hard crashes and intentionally broken prompts. This is the fixed version.

---

## What it does

You hit the `/analyze` endpoint with a PDF (earnings report, 10-K, whatever) and a question. Four AI agents then work through it sequentially:

1. **Verifier** — checks it's actually a financial document before wasting tokens on garbage input
2. **Financial Analyst** — pulls out the real numbers, trends, margins, answers your question
3. **Investment Advisor** — looks at those findings and flags opportunities/concerns
4. **Risk Assessor** — categorizes risks by type (market, credit, regulatory, etc.) and rates them

Each agent only sees what's in the document. No making things up.

---

## Bugs fixed

### Hard crashes / wrong behavior

**tools.py**
- `from crewai_tools import tools` → doesn't exist, should be `from crewai.tools import tool`
- `Pdf` was used but never imported anywhere → switched to `PyPDFLoader` from langchain
- All three tool methods were `async def` — CrewAI calls tools synchronously, async here means the agent gets a coroutine object back instead of actual data, silently breaks everything
- None of the tools had the `@tool` decorator so CrewAI couldn't register them

**agents.py**
- `from crewai.agents import Agent` → that submodule doesn't exist
- `llm = llm` → NameError, llm was never defined before this line
- `tool=` instead of `tools=` → wrong keyword, agent ends up with no tools
- `max_iter=1` on every agent → one thinking step before giving up, useless for anything real
- `max_rpm=1` → one API call per minute, everything just stalls
- verifier, investment_advisor, risk_assessor were defined but never added to the Crew

**task.py**
- Every single task was assigned to `financial_analyst`, even the ones meant for other agents
- No `context=[]` between tasks, so each agent started blind with no idea what the previous one found
- Task variable was named `analyze_financial_document` — same name as the FastAPI route function in main.py, Python silently overwrites the import

**main.py**
- Same name collision issue on the route handler side
- `file_path` was passed into `run_crew()` but never put in `kickoff(inputs={...})`, so agents never actually knew which file to read
- Crew was initialized with only 1 agent and 1 task

**requirements.txt**
- Missing: `python-dotenv`, `uvicorn`, `python-multipart`, `pypdf`, `langchain-community`, `langchain-openai`
- The app would install "successfully" then immediately crash on run

### Prompt issues

Every agent's goal, backstory, and task description was broken on purpose — telling agents to make up fake URLs, fabricate market data, contradict themselves, give unethical financial advice, ignore the actual document. Rewrote all of them to be specific, grounded in the document, and structured so the output is actually consistent and usable.

---

## Setup

You'll need Python 3.10+, an OpenAI API key, and optionally a Serper key if you want web search to work.

```bash
git clone https://github.com/YOUR_USERNAME/financial-document-analyzer
cd financial-document-analyzer

python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# add your keys in .env
```

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL_NAME=gpt-4o-mini
SERPER_API_KEY=...
```

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Go to `http://localhost:8000/docs` for the auto-generated Swagger UI, easiest way to test it.

---

## API

### GET /
Health check, returns 200.

### POST /analyze

| Field | Type | Required | Notes |
|---|---|---|---|
| `file` | PDF | yes | the financial document |
| `query` | string | no | defaults to a general analysis if omitted |

```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@data/TSLA-Q2-2025-Update.pdf" \
  -F "query=What are the revenue trends and main risks?"
```

```python
import requests

with open("data/TSLA-Q2-2025-Update.pdf", "rb") as f:
    r = requests.post(
        "http://localhost:8000/analyze",
        files={"file": ("TSLA-Q2-2025-Update.pdf", f, "application/pdf")},
        data={"query": "How's the cash flow situation?"}
    )
print(r.json()["analysis"])
```

Response:
```json
{
  "status": "success",
  "query": "What are the revenue trends and main risks?",
  "file_processed": "TSLA-Q2-2025-Update.pdf",
  "analysis": "..."
}
```

Errors: `400` for non-PDF uploads, `500` if something goes wrong in the pipeline (check terminal logs).

---

## Project structure

```
├── main.py           # FastAPI app, route handlers, crew runner
├── agents.py         # agent definitions
├── task.py           # task definitions, chained with context
├── tools.py          # PDF reader, investment + risk tools
├── requirements.txt
├── .env.example
├── data/             # temp storage for uploaded files
└── outputs/
```

---

*Analysis output is informational only, not financial advice.*
