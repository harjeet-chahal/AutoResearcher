import httpx
import logging
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from app.config.settings import settings

logger = logging.getLogger(__name__)

class SearchResult(BaseModel):
    url: str
    title: str
    content: str
    score: float = 0.0

class TavilyClient:
    """
    Async wrapper for Tavily Search API.
    """
    BASE_URL = "https://api.tavily.com/search"
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.TAVILY_API_KEY
        if not self.api_key:
            logger.warning("Tavily API Key not found. Search will fail unless mocked.")

    async def search(self, query: str, max_results: int = 5, search_depth: str = "basic") -> List[SearchResult]:
        """
        Executes a search query.
        """
        if not self.api_key:
             # Return dummy data if no key for independent testing
            logger.warning("Returning mock results due to missing API key.")
            return [
                SearchResult(url="https://example.com/mock", title="Mock Result", content=f"Mock content for {query}", score=0.99)
            ]

        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": search_depth,
            "include_answer": False,
            "include_images": False,
            "include_raw_content": False,
            "max_results": max_results,
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(self.BASE_URL, json=payload, timeout=10.0)
                response.raise_for_status()
                data = response.json()
                
                results = []
                for item in data.get("results", []):
                    results.append(SearchResult(
                        url=item.get("url"),
                        title=item.get("title"),
                        content=item.get("content"),
                        score=item.get("score", 0.0)
                    ))
                return results
            except httpx.HTTPError as e:
                logger.error(f"Tavily Search failed: {e}")
                return []
