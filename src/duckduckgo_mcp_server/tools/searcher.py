import urllib.parse
import httpx
from typing import List
from bs4 import BeautifulSoup
from mcp.server.fastmcp import Context

from duckduckgo_mcp_server.models.schemas import SafeSearchMode, SearchResult
from duckduckgo_mcp_server.core.limiter import RateLimiter

## --- Logger ---
from duckduckgo_mcp_server.utils.logger import get_logger
logger = get_logger(__name__)

class DuckDuckGoSearcher:
    BASE_URL = "https://html.duckduckgo.com/html"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    def __init__(self, safe_search: SafeSearchMode = SafeSearchMode.MODERATE, default_region: str = ""):
        """
        Initialize DuckDuckGo searcher

        Args:
            safe_search: SafeSearch filtering mode (STRICT/MODERATE/OFF) - fixed at startup
            default_region: Default region code (e.g., 'us-en', 'cn-zh', 'wt-wt' for no region)
        """
        self.rate_limiter = RateLimiter()
        self.safe_search = safe_search
        self.default_region = default_region

    def format_results_for_llm(self, results: List[SearchResult]) -> str:
        """Format results in a natural language style that's easier for LLMs to process"""
        if not results:
            return "No results were found for your search query. This could be due to DuckDuckGo's bot detection or the query returned no matches. Please try rephrasing your search or try again in a few minutes."

        output = []
        output.append(f"Found {len(results)} search results:\n")

        for result in results:
            output.append(f"{result.position}. {result.title}")
            output.append(f"   URL: {result.link}")
            output.append(f"   Summary: {result.snippet}")
            output.append("")  # Empty line between results

        return "\n".join(output)

    async def search(
        self, query: str, ctx: Context, max_results: int = 10, region: str = ""
    ) -> List[SearchResult]:
        """
        Search DuckDuckGo

        Args:
            query: Search query
            ctx: MCP context
            max_results: Maximum results to return
            region: Region code (empty = use default, or specify like 'us-en', 'cn-zh', 'jp-ja')
        """
        try:
            # Apply rate limiting
            await self.rate_limiter.acquire()

            # Use provided region or fall back to default
            effective_region = region if region else self.default_region

            # Create form data for POST request
            data = {
                "q": query,
                "b": "",
                "kl": effective_region,  # Region/language code
                "kp": self.safe_search.value,  # SafeSearch mode (fixed)
            }

            await ctx.info(f"Searching DuckDuckGo for: {query} (SafeSearch: {self.safe_search.name}, Region: {effective_region or 'default'})")

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.BASE_URL, data=data, headers=self.HEADERS, timeout=30.0
                )
                response.raise_for_status()

            # Parse HTML response
            soup = BeautifulSoup(response.text, "html.parser")
            if not soup:
                await ctx.error("Failed to parse HTML response")
                return []

            results = []
            for result in soup.select(".result"):
                title_elem = result.select_one(".result__title")
                if not title_elem:
                    continue

                link_elem = title_elem.find("a")
                if not link_elem:
                    continue

                title = link_elem.get_text(strip=True)
                link = link_elem.get("href", "")

                # Skip ad results
                if "y.js" in link:
                    continue

                # Clean up DuckDuckGo redirect URLs
                if link.startswith("//duckduckgo.com/l/?uddg="):
                    link = urllib.parse.unquote(link.split("uddg=")[1].split("&")[0])

                snippet_elem = result.select_one(".result__snippet")
                snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""

                results.append(
                    SearchResult(
                        title=title,
                        link=link,
                        snippet=snippet,
                        position=len(results) + 1,
                    )
                )

                if len(results) >= max_results:
                    break

            await ctx.info(f"Successfully found {len(results)} results")
            return results

        except httpx.TimeoutException:
            await ctx.error("Search request timed out")
            return []
        except httpx.HTTPError as e:
            await ctx.error(f"HTTP error occurred: {str(e)}")
            return []
        except Exception as e:
            await ctx.error(f"Unexpected error during search: {str(e)}")
            logger.exception("Unexpected error during DuckDuckGo search")
            return []