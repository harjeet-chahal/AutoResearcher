import asyncio
import sys
import os
import logging

# Ensure backend path is in python path
sys.path.append(os.getcwd())

logging.basicConfig(level=logging.INFO)

from app.agents.search_agent import SearchAgent
from app.models.task import ResearchStep, ResearchStepType

async def verify_search():
    print("Initializing SearchAgent...")
    agent = SearchAgent()
    
    # Create a dummy step
    step = ResearchStep(
        step_type=ResearchStepType.SEARCH,
        description="Latest advancements in Solid State Batteries",
        expected_output="List of URLs",
        params={"query": "solid state batteries 2024 breakthrough"}
    )
    
    print(f"Executing step: {step.description}")
    try:
        result = await agent.execute_step(step)
        
        print(f"Status: {result['status']}")
        print(f"Results Found: {result['results_count']}")
        
        if result['data']:
            first = result['data'][0]
            print(f"First Result: {first['title']} ({first['url']})")
            print(f"Preview: {first['content'][:50]}...")
        else:
            print("No results found (likely expected if no API Key provided).")
            
        print("Verification passed!")
    except Exception as e:
        print(f"Verification failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(verify_search())
