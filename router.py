"""
==========================================================
Agent Router
==========================================================

The Router classifies user intent and delegates to the
appropriate handler:

  chat     → Direct LLM conversation
  math     → Calculator tool
  search   → Web search + LLM synthesis
  planner  → Plan-then-execute reasoning
"""

from langchain_core.messages import HumanMessage, SystemMessage

from config import llm
from graph import graph
from prompts import (
    INTENT_PROMPT,
    CHAT_PROMPT,
    WEB_SEARCH_PROMPT,
    PLANNER_PROMPT,
    CHAT_WITH_PLAN_PROMPT,
    REFLECTION_PROMPT,
    ERROR_PROMPT,
)
from tools.calculator import calculator
from tools.web_search import web_search


# ==========================================================
# Intent Classifier
# ==========================================================

class IntentClassifier:

    VALID_INTENTS = {"chat", "math", "search", "planner"}

    def classify(self, query: str) -> str:
        """
        Classify the user query into one of the 4 intent categories.
        Falls back to 'chat' on any failure.
        """

        try:

            prompt = INTENT_PROMPT.format(query=query)

            response = llm.invoke([HumanMessage(content=prompt)])

            intent = response.content.strip().lower()

            # Clean up any extra text
            for valid in self.VALID_INTENTS:
                if valid in intent:
                    return valid

            return "chat"

        except Exception:
            return "chat"


# ==========================================================
# Handler: Chat
# ==========================================================

class ChatHandler:

    def handle(self, query: str) -> str:

        try:

            result = graph.invoke(
                {"messages": [HumanMessage(content=query)]}
            )

            messages = result.get("messages", [])

            if messages:
                last = messages[-1]
                if hasattr(last, "content"):
                    return last.content

            return "I couldn't generate a response. Please try again."

        except Exception as e:
            return f"Chat error: {str(e)}"


# ==========================================================
# Handler: Math / Calculator
# ==========================================================

class MathHandler:

    def handle(self, query: str) -> str:

        try:

            # Ask LLM to extract just the math expression
            extraction_prompt = f"""
Extract ONLY the mathematical expression from this query.
Return ONLY the expression, nothing else.
No words, no explanation.

Query: {query}

Examples:
Query: "what is 2 + 2" → 2 + 2
Query: "calculate square root of 144" → sqrt(144)
Query: "what is 15 percent of 200" → 200 * 0.15
"""

            response = llm.invoke(
                [HumanMessage(content=extraction_prompt)]
            )

            expression = response.content.strip()

            # Run through calculator
            calc_result = calculator.calculate(expression)

            # If calculator succeeded, format nicely
            if not calc_result.startswith("Error"):

                format_prompt = f"""
The user asked: {query}
The mathematical result is: {calc_result}

Write a clear, natural response presenting this result.
Keep it brief (1-2 sentences).
"""
                final = llm.invoke(
                    [HumanMessage(content=format_prompt)]
                )
                return final.content.strip()

            # Fallback: let the graph handle it
            result = graph.invoke(
                {"messages": [HumanMessage(content=query)]}
            )
            messages = result.get("messages", [])
            if messages:
                return messages[-1].content

            return calc_result

        except Exception as e:
            return f"Math error: {str(e)}"


# ==========================================================
# Handler: Web Search
# ==========================================================

class SearchHandler:

    def handle(self, query: str) -> str:

        try:

            # Perform web search
            search_results = web_search.search_web(query)

            if "Search failed" in search_results or "No results" in search_results:
                # Fallback to graph
                result = graph.invoke(
                    {"messages": [HumanMessage(content=query)]}
                )
                messages = result.get("messages", [])
                if messages:
                    return messages[-1].content
                return "I couldn't find relevant information. Please try rephrasing."

            # Synthesize results with LLM
            prompt = WEB_SEARCH_PROMPT.format(
                context=search_results,
                query=query
            )

            response = llm.invoke([HumanMessage(content=prompt)])

            return response.content.strip()

        except Exception as e:
            return f"Search error: {str(e)}"


# ==========================================================
# Handler: Planner (Plan → Execute → Reflect)
# ==========================================================

class PlannerHandler:

    def handle(self, query: str) -> str:

        try:

            # Step 1: Generate plan
            plan_prompt = PLANNER_PROMPT.format(query=query)
            plan_response = llm.invoke(
                [HumanMessage(content=plan_prompt)]
            )
            plan = plan_response.content.strip()

            # Step 2: Execute with plan as context
            exec_prompt = CHAT_WITH_PLAN_PROMPT.format(
                plan=plan,
                query=query
            )
            exec_response = llm.invoke(
                [HumanMessage(content=exec_prompt)]
            )
            answer = exec_response.content.strip()

            # Step 3: Reflect and refine
            reflect_prompt = REFLECTION_PROMPT.format(
                query=query,
                answer=answer
            )
            final_response = llm.invoke(
                [HumanMessage(content=reflect_prompt)]
            )

            return final_response.content.strip()

        except Exception as e:
            return f"Planner error: {str(e)}"


# ==========================================================
# Agent Router (Main Entry Point)
# ==========================================================

class AgentRouter:

    def __init__(self):
        self.classifier = IntentClassifier()
        self.handlers = {
            "chat":    ChatHandler(),
            "math":    MathHandler(),
            "search":  SearchHandler(),
            "planner": PlannerHandler(),
        }

    def run(self, query: str) -> str:
        """
        Classify intent and route to the correct handler.

        Args:
            query: The user's input message.

        Returns:
            The assistant's response string.
        """

        if not query or not query.strip():
            return "Please enter a message."

        try:

            # Classify intent
            intent = self.classifier.classify(query)

            # Route to handler
            handler = self.handlers.get(intent, self.handlers["chat"])

            response = handler.handle(query)

            return response

        except Exception as e:
            try:
                error_response = llm.invoke(
                    [HumanMessage(content=ERROR_PROMPT)]
                )
                return error_response.content.strip()
            except Exception:
                return "An unexpected error occurred. Please try again."
