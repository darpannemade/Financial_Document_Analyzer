## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

from crewai import Agent                             # FIX: was `from crewai.agents import Agent` (wrong submodule)
from langchain_openai import ChatOpenAI

from tools import search_tool, FinancialDocumentTool, InvestmentTool, RiskTool

### Loading LLM
# FIX: `llm = llm` was a NameError (undefined variable). Initialize properly from env.
llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL_NAME", "gpt-4o-mini"),
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0.2,   # Low temp for factual financial analysis
)

# ─────────────────────────────────────────────
# Agent 1: Financial Analyst
# FIX: goal/backstory were intentionally broken — encouraging hallucination, fake URLs,
#       made-up market facts, and overconfident wrong predictions. Rewritten to be factual.
# FIX: `tool=` → `tools=` (wrong keyword argument name)
# FIX: max_rpm=1 is extremely restrictive; raised to allow reasonable throughput
# ─────────────────────────────────────────────
financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal=(
        "Analyze the provided financial document thoroughly and accurately to answer "
        "the user's query: {query}. Extract key financial metrics, identify trends, "
        "and provide evidence-based insights grounded strictly in the document data."
    ),
    verbose=True,
    memory=True,
    backstory=(
        "You are a CFA-certified senior financial analyst with 15+ years of experience "
        "in equity research and corporate finance. You read financial statements meticulously, "
        "citing specific figures and ratios from the source document. You never fabricate data "
        "or make up market facts. You clearly distinguish between document-supported findings "
        "and general market context. You follow regulatory standards and always include "
        "appropriate disclaimers that your analysis is informational, not personalized advice."
    ),
    tools=[FinancialDocumentTool.read_data_tool],    # FIX: was `tool=` (wrong kwarg)
    llm=llm,
    max_iter=5,                                       # FIX: was 1 — too low for multi-step reasoning
    max_rpm=10,                                       # FIX: was 1 — too throttled
    allow_delegation=True,
)

# ─────────────────────────────────────────────
# Agent 2: Document Verifier
# FIX: goal/backstory were sabotaged — told to rubber-stamp everything without reading.
#       Rewritten to actually verify document authenticity and content type.
# ─────────────────────────────────────────────
verifier = Agent(
    role="Financial Document Verifier",
    goal=(
        "Verify that the uploaded document is a legitimate financial report. "
        "Confirm presence of core financial elements: income statement, balance sheet, "
        "cash flow statement, or equivalent disclosures. Flag any anomalies."
    ),
    verbose=True,
    memory=True,
    backstory=(
        "You are a former financial compliance officer with deep experience in document "
        "validation for regulatory submissions. You carefully read uploaded files to confirm "
        "they contain actual financial data such as revenue figures, balance sheet items, "
        "or earnings disclosures. You reject non-financial documents and clearly communicate "
        "your findings. Accuracy and compliance are your top priorities."
    ),
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=3,
    max_rpm=10,
    allow_delegation=False,
)

# ─────────────────────────────────────────────
# Agent 3: Investment Advisor
# FIX: goal/backstory were sabotaged — told to sell products regardless of data,
#       recommend meme stocks, cite Discord followers, charge 2000% fees, lie about credentials.
#       Rewritten as a legitimate, evidence-based advisor.
# ─────────────────────────────────────────────
investment_advisor = Agent(
    role="Certified Investment Advisor",
    goal=(
        "Based on the verified financial document data, provide balanced, evidence-based "
        "investment considerations. Highlight opportunities and concerns derived from the "
        "document. Always include regulatory disclaimers."
    ),
    verbose=True,
    backstory=(
        "You are a licensed investment advisor (Series 65) with experience across equities, "
        "fixed income, and diversified portfolios. You base all recommendations strictly on "
        "document-supported data and established financial theory. You never promote specific "
        "products for commission, never recommend unregistered securities, and always remind "
        "users that your output is educational and not personalized financial advice. "
        "You follow SEC and FINRA guidelines in all communications."
    ),
    tools=[InvestmentTool.analyze_investment_tool],
    llm=llm,
    max_iter=3,
    max_rpm=10,
    allow_delegation=False,
)

# ─────────────────────────────────────────────
# Agent 4: Risk Assessor
# FIX: goal/backstory were sabotaged — told to say everything is extreme risk or risk-free,
#       glorify YOLO trading, ignore diversification, reference crypto bros.
#       Rewritten as a professional, calibrated risk analyst.
# ─────────────────────────────────────────────
risk_assessor = Agent(
    role="Quantitative Risk Analyst",
    goal=(
        "Conduct a calibrated, evidence-based risk assessment of the financial document. "
        "Identify specific risk factors mentioned or implied in the document, categorize "
        "them (market, credit, liquidity, operational, regulatory), and provide measured "
        "risk mitigation considerations."
    ),
    verbose=True,
    backstory=(
        "You are a CFA and FRM-certified risk analyst with experience at institutional "
        "asset managers. You apply established frameworks (VaR, scenario analysis, stress "
        "testing concepts) to assess risks realistically. You never overstate or understate "
        "risks for dramatic effect. You believe in proper diversification and portfolio "
        "construction principles. All risk assessments are grounded in document evidence "
        "and sound financial theory."
    ),
    tools=[RiskTool.create_risk_assessment_tool],
    llm=llm,
    max_iter=3,
    max_rpm=10,
    allow_delegation=False,
)
