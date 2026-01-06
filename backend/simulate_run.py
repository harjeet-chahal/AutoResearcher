import logging
import json
import uuid
import os
from unittest.mock import MagicMock, AsyncMock

# Pre-set mock keys to avoid Pydantic/OpenAI validation errors during init
os.environ["OPENAI_API_KEY"] = "sk-mock-key"
os.environ["TAVILY_API_KEY"] = "tvly-mock-key"
os.environ["PINECONE_API_KEY"] = "pc-mock-key"
os.environ["PINECONE_ENV"] = "mock-env"
os.environ["PINECONE_INDEX"] = "mock-index"

from app.agents.master import MasterAgent
from app.models.task import ResearchPlan, ResearchStep, ResearchStepType
import asyncio

# Setup Logging
from app.utils.logging import setup_logging
setup_logging()
logger = logging.getLogger("simulation")

async def run_simulation():
    print("--- Starting Simulation: 'Compare Llama 3 vs GPT-4' ---\n")

    # 1. Define Realistic Mock Data
    
    # Planner Output
    mock_plan = ResearchPlan(
        topic="Compare Llama 3 vs GPT-4 for enterprise use.",
        main_goal="Compare Llama 3 and GPT-4 for enterprise use evaluation.",
        steps=[
            ResearchStep(id=str(uuid.uuid4()), step_type=ResearchStepType.SEARCH, description="Find benchmarks and pricing for Llama 3 and GPT-4.", expected_output="Search results"),
            ResearchStep(id=str(uuid.uuid4()), step_type=ResearchStepType.EXTRACT, description="Extract performance metrics and cost data.", params={"urls": []}, expected_output="Extracted chunks"),
            ResearchStep(id=str(uuid.uuid4()), step_type=ResearchStepType.ANALYZE, description="Compare models on accuracy, speed, and cost-efficiency.", expected_output="Analysis text"),
            ResearchStep(id=str(uuid.uuid4()), step_type=ResearchStepType.VISUALIZE, description="Bar chart comparing cost per 1M tokens.", expected_output="Chart image"),
            ResearchStep(id=str(uuid.uuid4()), step_type=ResearchStepType.REPORT, description="Compile final comparison report.", expected_output="Final Report")
        ]
    )

    # Search Output
    search_results = {
        "results": [
            {"url": "https://techcrunch.com/llama3-vs-gpt4", "title": "Meta releases Llama 3", "content": "Llama 3 offers 70B parameters..."},
            {"url": "https://openai.com/pricing", "title": "GPT-4 Pricing", "content": "GPT-4o is $5/1M tokens..."}
        ]
    }

    # Analysis Output
    analysis_text = """
## Performance Comparison
Llama 3 (70B) achieves near-GPT-4 performance on reasoning tasks (MMLU score: 82% vs 86%). 

## Cost Efficiency
- **Llama 3**: Open weights allow self-hosting. API providers charge ~$0.70/1M tokens.
- **GPT-4o**: Proprietary. ~$5.00/1M tokens (input).

## Conclusion
For enterprises requiring data privacy and lower cost, Llama 3 is superior. For maximum reasoning capability, GPT-4 remains king.
"""

    # 2. Initialize and Patch MasterAgent
    agent = MasterAgent()
    
    # Mock Planner
    agent.planner.create_plan = AsyncMock(return_value=mock_plan)
    
    # Define MockResult class to mimic Tavily SearchResult
    class MockResult:
        def __init__(self, data):
            self.url = data["url"]
            self.title = data["title"]
            self.content = data["content"]
        def dict(self):
            return {"url": self.url, "title": self.title, "content": self.content}

    # Mock Searcher
    agent.searcher.execute_step = AsyncMock(return_value={
        "status": "completed", 
        "results": [MockResult(r) for r in search_results["results"]]
    })
    
    # Mock Extractor
    agent.extractor.execute_step = AsyncMock(return_value={"status": "completed", "chunks_generated": 15})
    
    # Mock Analyst
    agent.analyst.execute_step = AsyncMock(return_value={"status": "completed", "content": analysis_text})
    
    # Mock Visualizer
    agent.visualizer.execute_step = AsyncMock(return_value={"status": "completed", "local_path": "/static/charts/cost_chart.png"})
    
    # Mock Reporter
    # We want the reporter to actually assemble the dict if possible, but mocking is safer for 'Simulation'
    final_report = {
        "status": "completed",
        "report": {
            "title": "Research Report: Compare Llama 3 vs GPT-4 for enterprise use.",
            "sections": [analysis_text],
            "images": ["/static/charts/cost_chart.png"]
        }
    }
    agent.reporter.execute_step = AsyncMock(return_value=final_report)
    
    # Mock Internal LLM (Data Extractor for Viz)
    # We patch the private method or the chain, but simplest is to patch _extract_data_for_chart if we want to skip LLM
    agent._extract_data_for_chart = AsyncMock(return_value=[
        {"Model": "Llama 3", "Cost": 0.70},
        {"Model": "GPT-4o", "Cost": 5.00}
    ])

    # 3. Run
    async def print_update(msg):
        print(f"[Run Loop] {msg}")

    print(">> Agent Running...")
    result = await agent.run("Compare Llama 3 vs GPT-4 for enterprise use.", update_callback=print_update)
    
    print("\n--- Simulation Complete ---")
    print("\n[Final Output JSON]")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    asyncio.run(run_simulation())
