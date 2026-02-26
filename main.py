from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
import os
import uuid

from crewai import Crew, Process

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
# FIX: imported task objects with corrected names (analyze_financial_document_task, etc.)
#      Previously `analyze_financial_document` clashed with the FastAPI route function below.
from task import (
    verification,
    analyze_financial_document_task,
    investment_analysis,
    risk_assessment,
)

app = FastAPI(
    title="Financial Document Analyzer",
    description="AI-powered financial document analysis using CrewAI multi-agent system",
    version="1.0.0",
)


def run_crew(query: str, file_path: str) -> str:
    """Run the full multi-agent CrewAI pipeline on a financial document.

    FIX: `file_path` was accepted as a parameter but never passed to agents/tasks.
    Now passed via `inputs` dict so agents can access it via {file_path} interpolation.
    FIX: Crew only had `financial_analyst` — all 4 agents now included.
    FIX: Tasks list was only [analyze_financial_document] — now all 4 tasks in order.
    """
    financial_crew = Crew(
        agents=[financial_analyst, verifier, investment_advisor, risk_assessor],
        tasks=[
            verification,
            analyze_financial_document_task,
            investment_analysis,
            risk_assessment,
        ],
        process=Process.sequential,
        verbose=True,
    )

    result = financial_crew.kickoff(inputs={"query": query, "file_path": file_path})
    return str(result)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "Financial Document Analyzer API is running", "version": "1.0.0"}


# FIX: Route was named `analyze_financial_document` — same name as the imported Task object.
#      Python silently overwrote the Task import, causing a NameError at crew kickoff.
#      Renamed route function to `analyze_document`.
@app.post("/analyze")
async def analyze_document(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
):
    """Upload a financial PDF and receive AI-powered analysis.

    - **file**: PDF financial document (required)
    - **query**: Specific question or analysis request (optional)
    """
    # Validate file type
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"

    try:
        os.makedirs("data", exist_ok=True)
        os.makedirs("outputs", exist_ok=True)

        # Save uploaded file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # FIX: validate query properly (original check `query==""` missed whitespace-only strings)
        if not query or not query.strip():
            query = "Analyze this financial document for investment insights"

        # Run the full agent pipeline
        response = run_crew(query=query.strip(), file_path=file_path)

        return JSONResponse(content={
            "status": "success",
            "query": query.strip(),
            "file_processed": file.filename,
            "analysis": response,
        })

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing financial document: {str(e)}"
        )

    finally:
        # Clean up uploaded temp file
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
