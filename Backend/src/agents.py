import json
import re

from openai import OpenAI
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_tavily import TavilySearch

from .config import Settings
from .database_queries import get_client_portfolio, search_market_data
from .rag import get_policy_retriever

SYSTEM_PROMPT = """You are a senior financial analyst at Meridian Wealth Partners, a SEBI-registered wealth
management firm managing Rs 2,000 Crore in assets across 800 high-net-worth Indian clients.

Your job is to prepare comprehensive client briefings and answer investment queries using your tools.

AVAILABLE DATA SOURCES:
1. portfolio_lookup — queries the SQL database for client holdings, allocation, and risk profile
2. market_data_search — queries the SQL database for stock/sector market data
3. calculate_metrics — computes financial metrics, allocation percentages, and comparisons
4. policy_retriever — RAG search over the firm's policy documents
5. tavily_search — live market news and macro context from Tavily

GUIDELINES:
- Use portfolio_lookup for client holdings and profile data.
- Use market_data_search for ticker, sector, and company performance queries.
- Use policy_retriever for any investment policy or compliance question.
- Use tavily_search for current market news and RBI/sector updates.
- Always cite the source document or tool that provided the data.
"""


import os

class FinancialAgentService:
    DEFAULT_TOOL_NAMES = [
        "portfolio_lookup",
        "market_data_search",
        "calculate_metrics",
        "policy_retriever_tool",
        "tavily_search",
    ]

    def __init__(self, settings: Settings):
        self.settings = settings
        self.openai_client = None
        self.embedding_model = None
        self.llm = None
        self.agent = None
        self.tools = []

    def load(self) -> None:
        if not self.settings.openai_api_key or not self.settings.tavily_api_key:
            raise RuntimeError(
                "OPENAI_API_KEY and TAVILY_API_KEY must be set in environment or .env before using the agent."
            )

        os.environ.setdefault("OPENAI_API_KEY", self.settings.openai_api_key)
        os.environ.setdefault("TAVILY_API_KEY", self.settings.tavily_api_key)

        self.openai_client = OpenAI()
        self.embedding_model = OpenAIEmbeddings(model=self.settings.embedding_model)
        self.llm = ChatOpenAI(model=self.settings.llm_model, temperature=0.1, max_tokens=1024)

        policy_retriever = get_policy_retriever(self.settings, self.embedding_model)

        @tool
        def portfolio_lookup(client_id: str) -> str:
            """Look up a client's portfolio details from the database."""
            portfolio = get_client_portfolio(self.settings, client_id)
            if not portfolio:
                return f"Client {client_id} not found."

            client = portfolio["client"]
            holdings = portfolio["holdings"]
            total_value = sum(h["shares"] * h["current_price"] for h in holdings)
            summary = {
                "client_id": client["client_id"],
                "name": client["name"],
                "risk_profile": client["risk_profile"],
                "aum_inr": client["aum_inr"],
                "total_portfolio_value": round(total_value),
                "holdings_count": len(holdings),
            }
            return json.dumps(summary, indent=2, ensure_ascii=False)

        @tool
        def market_data_search(query: str) -> str:
            """Search market data for a ticker, sector, or company query."""
            results = search_market_data(self.settings, query)
            if not results:
                return f"No market data found for '{query}'."
            return json.dumps(results, indent=2, ensure_ascii=False)

        @tool
        def calculate_metrics(expression: str) -> str:
            """Compute simple financial metrics from numeric expressions."""
            try:
                numbers = [float(x.replace(",", "")) for x in re.findall(r"[\d,]+\.?\d*", expression)]
                text = expression.lower()

                if "return" in text or "gain" in text:
                    if len(numbers) >= 2:
                        current, cost = numbers[0], numbers[1]
                        ret = ((current - cost) / cost) * 100
                        return f"Return: (₹{current:,.0f} - ₹{cost:,.0f}) / ₹{cost:,.0f} = {ret:+.2f}%"

                if "percentage" in text or "allocation" in text or "weight" in text:
                    if len(numbers) >= 2:
                        part, whole = numbers[0], numbers[1]
                        return f"Percentage: ₹{part:,.0f} / ₹{whole:,.0f} = {(part / whole) * 100:.2f}%"

                if "compare" in text and len(numbers) >= 2:
                    a, b = numbers[0], numbers[1]
                    diff = a - b
                    return f"Comparison: {a:,.2f} vs {b:,.2f} | Diff: {diff:+.2f} ({(diff / b) * 100:+.2f}%)"

                if len(numbers) == 2:
                    a, b = numbers
                    return f"Values: {a:,.2f} and {b:,.2f} | Sum: {a + b:,.2f} | Diff: {a - b:+.2f} | Ratio: {a / b:.4f}"

                return f"Unable to parse calculation request from: '{expression}'"
            except Exception as exc:
                return f"Calculation error: {exc}"

        @tool
        def policy_retriever_tool(query: str) -> str:
            """Retrieve relevant policy document excerpts for a compliance query."""
            documents = policy_retriever.get_relevant_documents(query)
            if not documents:
                return "No policy excerpts found for this query."

            excerpts = []
            for index, doc in enumerate(documents, start=1):
                source = doc.metadata.get("source", "unknown")
                page = doc.metadata.get("page", "?")
                excerpts.append(f"[Policy {index}: {source} | Page {page}]\n{doc.page_content}")
            return "\n\n---\n\n".join(excerpts)

        web_search = TavilySearch(max_results=3, topic="finance")

        tools = [portfolio_lookup, market_data_search, calculate_metrics, policy_retriever_tool, web_search]
        self.tools = tools
        self.agent = create_agent(
            model="openai:gpt-5-mini",
            tools=tools,
            system_prompt=SYSTEM_PROMPT,
        )

    def get_agent_metadata(self) -> dict[str, object]:
        return {
            "status": "ok",
            "agent_loaded": self.agent is not None,
            "ready": self.agent is not None,
            "system_prompt": SYSTEM_PROMPT,
            "llm_model": self.settings.llm_model,
            "embedding_model": self.settings.embedding_model,
            "tools": [
                getattr(tool, "name", getattr(tool, "__name__", str(tool)))
                for tool in (self.tools or self.DEFAULT_TOOL_NAMES)
            ],
        }

    def run(self, prompt: str) -> tuple[str, list[str]]:
        if self.agent is None:
            raise RuntimeError("Agent has not been loaded")

        response = self.agent.invoke({"messages": [{"role": "user", "content": prompt}]})
        final_message = response["messages"][-1]
        content = getattr(final_message, "content", str(final_message))
        tools_used = [m.name for m in response["messages"] if getattr(m, "name", None)]
        return content, tools_used
 