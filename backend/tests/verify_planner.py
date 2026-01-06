import asyncio
import sys
import os

# Ensure backend path is in python path
sys.path.append(os.getcwd())

from app.agents.planner_agent import PlannerAgent
from app.models.task import ResearchPlan
from langchain_core.messages import AIMessage

# Mock the LLM call to avoid needing a real API key for this test
async def mock_plan_test():
    print("Initializing PlannerAgent...")
    try:
        agent = PlannerAgent()
        
        # We will not actually call OpenAI here to save cost/keys, 
        # but we can verify that the class instantiates and the method signature is correct.
        # If we had a key, we'd run: plan = await agent.create_plan("Future of AI")
        
        print("Agent initialized successfully.")
        
        # Test the fallback mechanism manually or just print success if import worked.
        # Let's try to mock the _create_fallback_plan to see if it returns a valid object
        fallback = agent._create_fallback_plan("Test Topic", "Simulated Error")
        print(f"Fallback Plan Created: {fallback.model_dump_json(indent=2)}")
        
        assert isinstance(fallback, ResearchPlan)
        assert fallback.topic == "Test Topic"
        
        print("Verification passed!")
        
    except Exception as e:
        print(f"Verification failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(mock_plan_test())
