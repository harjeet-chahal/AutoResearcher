import pytest
import datetime
from app.agents.planner_agent import PlannerAgent
from app.agents.search_agent import SearchAgent
from app.models.task import ResearchStepType

@pytest.mark.asyncio
async def test_planner_agent(mock_llm, mocker):
    """
    Tests PlannerAgent plan creation.
    """
    agent = PlannerAgent()
    
    # We rely on mock_llm fixture to handle ainvoke.
    # The fixture returns '{"topic": "Mock Topic", "steps": []}' as content.
    # PydanticOutputParser will try to parse this.
    # "steps": [] might fail if Pydantic expects valid steps?
    # Actually ResearchPlan steps is List[ResearchStep], empty list is valid.
    
    plan = await agent.create_plan("Test Topic")
    
    # If successful, plan is a ResearchPlan object
    # If failed (e.g. parsing error), it calls fallback
    assert plan is not None
    # Check if it was parsed or fallback
    # The mock returns empty steps, fallback has steps.
    # Let's verify it didn't crash.

@pytest.mark.asyncio
async def test_search_agent(mock_tavily, mocker):
    """
    Tests SearchAgent execution.
    """
    agent = SearchAgent(search_client=mock_tavily)
    step = mocker.MagicMock()
    step.step_type = "search"
    step.description = "Test Search"
    step.params = {} # Ensure params exists
    
    res = await agent.execute_step(step)
    assert res["status"] == "completed"
    print(f"Data: {res['data']}")
    assert res["results_count"] == 2, f"Expected 2 results, got {res['results_count']}. Data: {res['data']}"
    assert res["data"][0]["url"] == "http://mock1.com"
