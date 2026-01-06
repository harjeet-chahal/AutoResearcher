import pytest
from app.agents.extraction_agent import ExtractionAgent
from app.agents.analysis_agent import AnalysisAgent
from app.agents.visualization_agent import VisualizationAgent
from app.models.task import ResearchStep, ResearchStepType

@pytest.mark.asyncio
async def test_extraction_agent(mock_pinecone, mocker):
    """
    Test Extraction flow (Scrape -> Chunk -> Embed).
    """
    agent = ExtractionAgent()
    
    # Mock Scraper
    mocker.patch("app.services.scraper.AsyncScraper.scrape_url", 
                 side_effect=lambda url: "Mocked Page Content " * 100)
    
    step = ResearchStep(
        step_type=ResearchStepType.EXTRACT,
        description="Extract",
        expected_output="Extracted text",
        params={"urls": ["http://test.com"]}
    )
    
    res = await agent.execute_step(step)
    assert res["status"] == "completed"
    assert res["chunks_generated"] > 0

@pytest.mark.asyncio
async def test_analysis_agent(mock_pinecone, mocker):
    """
    Test Analysis flow (Retrieve -> RAG).
    """
    # Manually patch the LLM instance calls
    # We use a real instance so LangChain recognizes it as a Runnable
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import AIMessage
    
    # Define a Mock class that inherits from ChatOpenAI to satisfy Pydantic and Runnable checks
    class MockChatModel(ChatOpenAI):
        async def ainvoke(self, *args, **kwargs):
            return AIMessage(content="Analysis Result")
            
    mock_llm_instance = MockChatModel(api_key="mock")
    
    # Inject 
    agent = AnalysisAgent(llm=mock_llm_instance)
    
    step = ResearchStep(
        step_type=ResearchStepType.ANALYZE,
        description="Analyze topic",
        expected_output="Analysis"
    )
    
    res = await agent.execute_step(step)
    assert res["status"] == "completed"
    assert res["content"] == "Analysis Result"

@pytest.mark.asyncio
async def test_visualization_agent(mocker):
    """
    Test Chart generation.
    """
    agent = VisualizationAgent()
    
    step = ResearchStep(
        step_type=ResearchStepType.VISUALIZE,
        description="Viz",
        expected_output="Chart",
        params={
            "data": [{"x": "A", "y": 10}, {"x": "B", "y": 20}],
            "chart_type": "bar"
        }
    )
    
    res = await agent.execute_step(step)
    assert res["status"] == "completed"
    assert res["image_path"].startswith("/static/visuals")
    assert "local_path" in res
