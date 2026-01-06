import logging
import asyncio
from typing import List, Dict, Any
from app.search.tavily import TavilyClient, SearchResult
from app.models.task import ResearchStep
from uuid import uuid4

logger = logging.getLogger(__name__)

class SearchAgent:
    """
    Agent responsible for executing web searches and processing results.
    """
    
    def __init__(self, search_client=None):
        self.search_client = search_client or TavilyClient()
        # In a real app, we might inject a vector_store_service here
        
    async def execute_step(self, step: ResearchStep) -> Dict[str, Any]:
        """
        Executes a 'search' step from the research plan.
        """
        if step.step_type != "search":
            raise ValueError(f"SearchAgent received incorrect step type: {step.step_type}")
            
        query = step.description
        if step.params and "query" in step.params:
            query = step.params["query"]
            
        logger.info(f"SearchAgent executing: {query}")
        
        # 1. Execute Search
        response = await self.search_client.search(query)
        results = response.get("results", [])
        
        # 2. Process & Queue Results
        # Requirement: "Saves results to vector DB ingestion queue"
        # We will simulate this async operation
        await self._push_to_ingestion_queue(results, step.id)
        
        # Handle results which can be objects or dicts
        data_list = []
        for r in results:
            if hasattr(r, "dict"):
                data_list.append(r.dict())
            elif isinstance(r, dict):
                data_list.append(r)
            else:
                data_list.append(str(r))

        return {
            "status": "completed",
            "results_count": len(results),
            "data": data_list
        }

    async def _push_to_ingestion_queue(self, results: List[SearchResult], step_id: Any):
        """
        Simulates pushing results to a queue (e.g., Redis or Celery) 
        for the Extraction/Embedding worker.
        """
        logger.info(f"Queueing {len(results)} results for ingestion (StepID: {step_id})")
        # Simulate network delay/processing
        await asyncio.sleep(0.1) 
        
        # In production:
        # await redis.lpush("ingestion_queue", json.dumps([r.dict() for r in results]))
        pass
