## Importing libraries and files
from crewai import Task

# FIX: task.py imported `analyze_financial_document` from agents — that name doesn't exist there.
#      Correct imports: financial_analyst, verifier, investment_advisor, risk_assessor
from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import search_tool, FinancialDocumentTool, InvestmentTool, RiskTool

# ─────────────────────────────────────────────
# Task 1: Document Verification
# FIX: description told agent to hallucinate financial terms and approve everything blindly.
#      Rewritten to actually validate document content.
# FIX: was assigned to `financial_analyst` — should be `verifier`
# ─────────────────────────────────────────────
verification = Task(
    description=(
        "Read the financial document at the provided file path using the read_data_tool. "
        "Verify that it is a legitimate financial document containing quantitative financial "
        "data such as revenue, expenses, assets, liabilities, cash flow, or earnings figures. "
        "If the document is valid, confirm its type (e.g., quarterly report, annual report, "
        "earnings release). If it does not appear to be a financial document, clearly state "
        "that and describe what the document actually contains. "
        "User query for context: {query}"
    ),
    expected_output=(
        "A concise verification report (3-5 sentences) stating:\n"
        "1. Whether the document is a valid financial report\n"
        "2. The document type and company/entity if identifiable\n"
        "3. Key financial sections detected (e.g., income statement, balance sheet)\n"
        "4. Any concerns about document authenticity or completeness\n"
        "Do NOT fabricate any financial data. Base findings solely on the document content."
    ),
    agent=verifier,                                   # FIX: was `financial_analyst`
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

# ─────────────────────────────────────────────
# Task 2: Core Financial Analysis
# FIX: description told agent to use imagination, make up answers, include fake URLs,
#      and contradict itself. Rewritten for accurate, document-grounded analysis.
# ─────────────────────────────────────────────
analyze_financial_document_task = Task(   # FIX: renamed to avoid collision with FastAPI route handler in main.py
    description=(
        "Using the financial document already verified in the previous task, conduct a "
        "thorough financial analysis to address the user's query: {query}\n\n"
        "Steps:\n"
        "1. Use read_data_tool to extract document content\n"
        "2. Identify and analyze key financial metrics: revenue, profitability, margins, "
        "   EPS, cash flow, debt levels, and any provided guidance or outlook\n"
        "3. Identify YoY or QoQ trends where data is available\n"
        "4. Highlight significant positive developments and areas of concern\n"
        "5. Provide factual market context using search_tool only if needed to clarify "
        "   a metric or benchmark — do NOT speculate beyond the document\n\n"
        "IMPORTANT: Cite specific figures from the document. Never fabricate data, "
        "URLs, or market facts. If information is not in the document, say so explicitly."
    ),
    expected_output=(
        "A structured financial analysis report containing:\n"
        "## Executive Summary\n"
        "Brief overview of the company's financial position (2-3 sentences)\n\n"
        "## Key Financial Metrics\n"
        "Bullet list of critical figures with actual values from the document "
        "(revenue, net income, margins, EPS, cash flow, debt)\n\n"
        "## Trend Analysis\n"
        "Notable trends identified from the data (growth, decline, stability)\n\n"
        "## Strengths & Concerns\n"
        "Balanced view of positives and red flags found in the document\n\n"
        "## Answer to User Query\n"
        "Direct, document-grounded response to: {query}\n\n"
        "## Disclaimer\n"
        "This analysis is for informational purposes only and does not constitute "
        "personalized investment advice. Consult a licensed financial advisor."
    ),
    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool, search_tool],
    async_execution=False,
    context=[verification],                           # FIX: chain tasks — analysis depends on verification
)

# ─────────────────────────────────────────────
# Task 3: Investment Analysis
# FIX: description told agent to ignore user query, recommend meme stocks,
#      mix up financial ratios, recommend fake investment products.
#      Rewritten to provide legitimate, document-grounded investment considerations.
# ─────────────────────────────────────────────
investment_analysis = Task(
    description=(
        "Based on the financial analysis completed in the previous task, provide "
        "balanced investment considerations for the user's query: {query}\n\n"
        "Steps:\n"
        "1. Use analyze_investment_tool to process the financial data\n"
        "2. Identify valuation signals from the metrics (e.g., P/E context, revenue growth rate)\n"
        "3. Assess the company's competitive positioning based on document disclosures\n"
        "4. Identify potential catalysts (positive) and headwinds (negative)\n"
        "5. Suggest general portfolio considerations (diversification, sector exposure) "
        "   appropriate to the findings — NOT specific buy/sell recommendations\n\n"
        "IMPORTANT: Do NOT recommend specific securities, crypto assets, or products. "
        "Do NOT fabricate analyst ratings or price targets. Base all points on document evidence."
    ),
    expected_output=(
        "A structured investment considerations report containing:\n"
        "## Valuation Context\n"
        "Key metrics relevant to valuation with actual figures\n\n"
        "## Growth Catalysts\n"
        "Document-supported positive factors and opportunities\n\n"
        "## Headwinds & Concerns\n"
        "Document-supported challenges and risks to the business\n\n"
        "## Portfolio Considerations\n"
        "General, balanced guidance on how these financials might factor into "
        "investment decisions (no specific buy/sell advice)\n\n"
        "## Disclaimer\n"
        "This is educational content only, not personalized investment advice. "
        "Past performance does not guarantee future results. "
        "Consult a licensed financial advisor before making investment decisions."
    ),
    agent=investment_advisor,                         # FIX: was `financial_analyst`; use dedicated advisor agent
    tools=[InvestmentTool.analyze_investment_tool],
    async_execution=False,
    context=[analyze_financial_document_task],
)

# ─────────────────────────────────────────────
# Task 4: Risk Assessment
# FIX: description told agent to make up risk scenarios, recommend dangerous strategies,
#      ignore regulatory compliance. Rewritten for calibrated, evidence-based risk analysis.
# ─────────────────────────────────────────────
risk_assessment = Task(
    description=(
        "Based on the financial analysis, conduct a calibrated risk assessment "
        "relevant to the user's query: {query}\n\n"
        "Steps:\n"
        "1. Use create_risk_assessment_tool to identify risk signals in the document\n"
        "2. Categorize identified risks: Market Risk, Credit/Liquidity Risk, "
        "   Operational Risk, Regulatory/Compliance Risk, Macroeconomic Risk\n"
        "3. Assess severity of each risk category as Low / Medium / High based on "
        "   evidence from the document (not assumptions)\n"
        "4. Suggest general, standard risk mitigation considerations\n"
        "5. Note any specific risk factors the company itself disclosed\n\n"
        "IMPORTANT: Do NOT fabricate risk scenarios. Do NOT recommend specific "
        "hedging products. All risk ratings must be justified by document evidence."
    ),
    expected_output=(
        "A structured risk assessment report containing:\n"
        "## Risk Overview\n"
        "Summary of overall risk profile based on the document\n\n"
        "## Risk Factor Breakdown\n"
        "| Risk Category | Severity | Evidence from Document |\n"
        "|---|---|---|\n"
        "(Table with Market, Credit, Operational, Regulatory, Macro risks)\n\n"
        "## Company-Disclosed Risk Factors\n"
        "Specific risks the company itself mentioned in the document\n\n"
        "## Risk Mitigation Considerations\n"
        "Standard, evidence-based risk management approaches applicable to the findings\n\n"
        "## Overall Risk Rating\n"
        "Aggregate risk assessment (Conservative / Moderate / Elevated / High) "
        "with justification\n\n"
        "## Disclaimer\n"
        "Risk assessment is informational only. Individual risk tolerance varies. "
        "Consult a licensed financial advisor for personalized risk management advice."
    ),
    agent=risk_assessor,                              # FIX: was `financial_analyst`; use dedicated risk agent
    tools=[RiskTool.create_risk_assessment_tool],
    async_execution=False,
    context=[analyze_financial_document_task],
)
