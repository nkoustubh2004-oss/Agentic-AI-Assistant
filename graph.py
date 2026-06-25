from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool

from config import llm
from tools.calculator import calculator
from tools.web_search import web_search


@tool
def calculate(expression: str) -> str:
    """
    Solve mathematical expressions.
    """
    return calculator.calculate(expression)


@tool
def web_search_tool(query: str) -> str:
    """
    Search the web for latest information.
    """
    return web_search.search_web(query)


SYSTEM_PROMPT = """
You are an intelligent Agentic AI Assistant.

Rules:

- Be professional.
- Think internally.
- Use tools whenever required.
- Never mention tool names.
- Never mention search engines.
- Never reveal reasoning.
- Give concise and accurate answers.
"""

graph = create_react_agent(
    model=llm,
    tools=[calculate, web_search_tool],
    prompt=SYSTEM_PROMPT,
)