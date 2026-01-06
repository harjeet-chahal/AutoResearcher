import logging
import asyncio
from typing import List, Dict, Any
from app.models.task import ResearchStep
from app.services.scraper import AsyncScraper
from app.vectorstore.pinecone_store import VectorStoreService
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

logger = logging.getLogger(__name__)

class ExtractionAgent:
    """
    Agent responsible for scraping content, chunking it, and storing embeddings.
    """
    def __init__(self):
        self.scraper = AsyncScraper()
        self.vector_store = VectorStoreService()
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )

    async def execute_step(self, step: ResearchStep) -> Dict[str, Any]:
        """
        Executes an 'extract' step.
        Expects 'urls' in step.params.
        """
        if step.step_type != "extract":
            raise ValueError(f"ExtractionAgent received incorrect step type: {step.step_type}")
            
        urls = step.params.get("urls", [])
        if not urls:
             logger.warning("No URLs provided for extraction.")
             return {"status": "failed", "error": "No URLs"}

        semaphore = asyncio.Semaphore(5) # Limit concurrency
        
        async def process_url(url: str):
            async with semaphore:
                logger.info(f"Extracting content from: {url}")
                try:
                    # 1. Scrape
                    content = await self.scraper.scrape_url(url)
                    if not content:
                        return 0
                        
                    # 2. Chunk
                    docs = [Document(page_content=content, metadata={"source": url, "step_id": str(step.id)})]
                    chunks = self.splitter.split_documents(docs)
                    
                    # 3. Embed & Store
                    await self.vector_store.upsert_documents(chunks)
                    return len(chunks)
                except Exception as e:
                    logger.error(f"Failed to process {url}: {e}")
                    return 0

        # Execute concurrently
        results = await asyncio.gather(*[process_url(u) for u in urls])
        
        total_chunks = sum(results)
        processed_count = len([r for r in results if r > 0])
            
        return {
            "status": "completed",
            "urls_processed": processed_count,
            "chunks_generated": total_chunks
        }
