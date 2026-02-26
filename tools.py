## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

from crewai.tools import tool                        # FIX: was `from crewai_tools import tools` (wrong module & name)
from crewai_tools import SerperDevTool               # FIX: was nested import path
from langchain_community.document_loaders import PyPDFLoader  # FIX: `Pdf` was never imported; use PyPDFLoader

## Creating search tool
search_tool = SerperDevTool()

## Creating custom pdf reader tool
class FinancialDocumentTool:

    @staticmethod
    @tool("Read Financial Document")                  # FIX: added @tool decorator so CrewAI can register it
    def read_data_tool(path: str = "data/sample.pdf") -> str:
        """Read and extract text content from a PDF financial document.

        Args:
            path: File path to the PDF document. Defaults to 'data/sample.pdf'.

        Returns:
            Full text content of the financial document.
        """
        # FIX: was `async def` — CrewAI tools must be synchronous
        if not os.path.exists(path):
            return f"Error: File not found at path '{path}'. Please provide a valid PDF file path."

        loader = PyPDFLoader(path)                    # FIX: `Pdf` was undefined; PyPDFLoader is the correct class
        docs = loader.load()

        full_report = ""
        for data in docs:
            content = data.page_content
            # Clean excessive blank lines
            while "\n\n" in content:
                content = content.replace("\n\n", "\n")
            full_report += content + "\n"

        return full_report if full_report.strip() else "No readable content found in the PDF."


## Creating Investment Analysis Tool
class InvestmentTool:

    @staticmethod
    @tool("Analyze Investment Data")
    def analyze_investment_tool(financial_document_data: str) -> str:
        """Analyze financial document data and extract key investment metrics.

        Args:
            financial_document_data: Raw text content from a financial document.

        Returns:
            Structured investment analysis summary.
        """
        # FIX: was `async def` — must be synchronous
        if not financial_document_data or not financial_document_data.strip():
            return "No financial data provided for investment analysis."

        # Normalize whitespace
        processed_data = " ".join(financial_document_data.split())

        # Basic keyword signal extraction for downstream LLM use
        keywords = [
            "revenue", "profit", "loss", "EPS", "EBITDA", "cash flow",
            "debt", "equity", "margin", "growth", "guidance", "outlook"
        ]
        found = [kw for kw in keywords if kw.lower() in processed_data.lower()]

        summary = (
            f"Document length: {len(processed_data)} characters.\n"
            f"Key financial terms detected: {', '.join(found) if found else 'None detected'}.\n"
            f"Content preview: {processed_data[:500]}..."
        )
        return summary


## Creating Risk Assessment Tool
class RiskTool:

    @staticmethod
    @tool("Create Risk Assessment")
    def create_risk_assessment_tool(financial_document_data: str) -> str:
        """Assess financial risk factors from document data.

        Args:
            financial_document_data: Raw text content from a financial document.

        Returns:
            Risk factor summary based on document content.
        """
        # FIX: was `async def` — must be synchronous
        if not financial_document_data or not financial_document_data.strip():
            return "No data provided for risk assessment."

        risk_keywords = [
            "risk", "uncertainty", "volatility", "debt", "loss", "decline",
            "lawsuit", "regulation", "competition", "macro", "inflation", "interest rate"
        ]
        found = [kw for kw in risk_keywords if kw.lower() in financial_document_data.lower()]

        return (
            f"Risk-related terms found: {', '.join(found) if found else 'None detected'}.\n"
            "Use these signals along with the full document for a thorough risk evaluation."
        )
