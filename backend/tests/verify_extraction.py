import asyncio
import sys
import os
import logging
from unittest.mock import MagicMock

# Ensure backend path is in python path
sys.path.append(os.getcwd())

logging.basicConfig(level=logging.INFO)

from app.agents.extraction_agent import ExtractionAgent
from app.models.task import ResearchStep, ResearchStepType

async def verify_extraction():
    print("Initializing ExtractionAgent...")
    
    # Mocking VectorStore to avoid needing real API keys for this test
    # We want to verify the scraping -> chunking logic primarily
    agent = ExtractionAgent()
    agent.vector_store.upsert_documents = MagicMock()
    async def async_upsert(*args):
        print(f"MOCK: Upserting {len(args[0])} documents.")
        return
    agent.vector_store.upsert_documents = async_upsert
    
    # Step with a dummy URL (we'll see if we can scrape a simple public site or mock the scraper)
    # Using example.com is usually safe and stable.
    step = ResearchStep(
        step_type=ResearchStepType.EXTRACT,
        description="Extract info from example.com",
        expected_output="Chunks in DB",
        # params={"urls": ["https://example.com"]}
        # Let's mock the scraper too to avoid network flake in tests
        params={"urls": ["http://mock-url.com"]}
    )
    
    # Mock Scraper
    agent.scraper.scrape_url = MagicMock()
    async def async_scrape(url):
        return """
        Example Domain
        This domain is for use in illustrative examples in documents. 
        You may use this domain in literature without prior coordination or asking for permission.
        More information...
        """ * 50 # Make it long enough to split
    agent.scraper.scrape_url = async_scrape
    
    print(f"Executing step for: {step.params['urls']}")
    try:
        result = await agent.execute_step(step)
        
        print(f"Status: {result['status']}")
        print(f"URLs Processed: {result['urls_processed']}")
        print(f"Chunks Generated: {result['chunks_generated']}")
        
        assert result['status'] == 'completed'
        assert result['chunks_generated'] > 0
        
        print("Verification passed!")
    except Exception as e:
        print(f"Verification failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(verify_extraction())
