import httpx
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class AsyncScraper:
    @staticmethod
    async def scrape_url(url: str) -> str:
        async with httpx.AsyncClient(follow_redirects=True, timeout=15.0) as client:
            try:
                # Mimic browser to avoid some bot blocks
                headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, "html.parser")
                
                # Remove script and style elements
                for script in soup(["script", "style", "nav", "footer"]):
                    script.extract()
                    
                text = soup.get_text()
                
                # Clean whitespace
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                clean_text = '\n'.join(chunk for chunk in chunks if chunk)
                
                return clean_text
            except Exception as e:
                logger.error(f"Failed to scrape {url}: {e}")
                return ""
