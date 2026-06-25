"""
==========================================================
Web Search Tool
==========================================================

Uses DuckDuckGo (via duckduckgo_search) for free,
no-API-key web search with clean result formatting.
"""

from duckduckgo_search import DDGS


# ==========================================================
# Web Search Class
# ==========================================================

class WebSearch:

    def __init__(self, max_results: int = 5):
        self.max_results = max_results

    def search_web(self, query: str) -> str:
        """
        Search the web using DuckDuckGo.

        Args:
            query: The search query string.

        Returns:
            Formatted search results as a string.
        """

        try:

            query = query.strip()

            if not query:
                return "Error: Empty search query provided."

            results = []

            with DDGS() as ddgs:
                raw = list(
                    ddgs.text(
                        query,
                        max_results=self.max_results
                    )
                )

            if not raw:
                return f"No results found for: '{query}'"

            for i, item in enumerate(raw, 1):
                title = item.get("title", "No title")
                body  = item.get("body",  "No description")
                href  = item.get("href",  "")

                results.append(
                    f"[{i}] {title}\n"
                    f"    {body}\n"
                    f"    Source: {href}"
                )

            return "\n\n".join(results)

        except Exception as e:
            return f"Search failed: {str(e)}. Please try again."


# ==========================================================
# Singleton Instance
# ==========================================================

web_search = WebSearch(max_results=5)
