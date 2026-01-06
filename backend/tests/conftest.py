import pytest
import os
from unittest.mock import MagicMock
from langchain_core.documents import Document
from langchain_core.messages import AIMessage

# 1. Mock Environment Variables BEFORE importing app
os.environ["OPENAI_API_KEY"] = "mock-openai-key"
os.environ["TAVILY_API_KEY"] = "mock-tavily-key"
os.environ["PINECONE_API_KEY"] = "mock-pinecone-key"
os.environ["PINECONE_ENV"] = "mock-env"
os.environ["PINECONE_INDEX"] = "mock-index"

@pytest.fixture
def mock_llm(mocker):
    """
    Mocks ChatOpenAI to return a predictable response.
    """
    # Create a mock response object as AIMessage
    mock_response = AIMessage(content='{"topic": "Mock Topic", "steps": []}')
    
    # Async invoke mock
    async def mock_ainvoke(*args, **kwargs):
        return mock_response

    # Mock the class in all locations it is used
    mock_class = mocker.MagicMock()
    instance = mock_class.return_value
    instance.ainvoke = mocker.AsyncMock(side_effect=mock_ainvoke)
    
    mocker.patch("app.agents.planner_agent.ChatOpenAI", mock_class)
    mocker.patch("app.agents.analysis_agent.ChatOpenAI", mock_class)
    mocker.patch("app.agents.master.ChatOpenAI", mock_class)
    
    return instance

@pytest.fixture
def mock_pinecone(mocker):
    """
    Mocks PineconeVectorStore.
    """
    mock = mocker.patch("app.vectorstore.pinecone_store.PineconeVectorStore")
    instance = mock.return_value
    
    async def mock_asimilarity_search(*args, **kwargs):
        return [
            Document(page_content="Mock doc 1 content", metadata={"source": "url1"}),
            Document(page_content="Mock doc 2 content", metadata={"source": "url2"})
        ]
    
    async def mock_aadd_documents(*args, **kwargs):
        return ["id1", "id2"]

    instance.asimilarity_search = mock_asimilarity_search
    instance.aadd_documents = mock_aadd_documents
    
    # Also mock from_existing_index factory
    mock.from_existing_index.return_value = instance
    return instance

@pytest.fixture
def mock_tavily(mocker):
    """
    Mocks TavilyClient.
    """
    # Patch where it is USED
    mock = mocker.patch("app.agents.search_agent.TavilyClient")
    instance = mock.return_value
    
    class MockSearchResult:
        def __init__(self, url, title, content):
            self.url = url
            self.title = title
            self.content = content
        def dict(self):
            return {"url": self.url, "title": self.title, "content": self.content}
    
    async def mock_search(*args, **kwargs):
        return {
            "results": [
                MockSearchResult("http://mock1.com", "Mock Title 1", "Content 1"),
                MockSearchResult("http://mock2.com", "Mock Title 2", "Content 2")
            ]
        }
    instance.search = mock_search
    return instance
