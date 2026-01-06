import logging
from typing import Dict, Any, List
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from app.models.task import ResearchStep
from app.vectorstore.pinecone_store import VectorStoreService
from app.config.settings import settings

logger = logging.getLogger(__name__)

class AnalysisAgent:
    """
    Agent responsible for synthesizing data using RAG.
    """
    def __init__(self, model_name: str = "gpt-4-turbo-preview", llm=None):
        self.vector_store = VectorStoreService()
        self.llm = llm or ChatOpenAI(
            model=model_name,
            temperature=0,
            openai_api_key=settings.OPENAI_API_KEY
        )

    async def execute_step(self, step: ResearchStep) -> Dict[str, Any]:
        """
        Executes an 'analyze' step.
        """
        if step.step_type != "analyze":
            raise ValueError(f"AnalysisAgent received incorrect step type: {step.step_type}")

        topic = step.description
        logger.info(f"Analyzing topic: {topic}")

        # 1. Retrieve Context
        # TODO: Filter by task_id in metadata if possible
        docs = await self.vector_store.similarity_search(topic, k=10)
        context_text = "\n\n".join([d.page_content for d in docs])
        
        if not context_text:
            logger.warning("No context found for analysis. Using internal knowledge only.")
            context_text = "No external documents found."

        # 2. Analyze with LLM
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an Expert Analyst. 
Your task is to answer the user's research question based STRICTLY on the provided context.
If the context doesn't contain the answer, state that clearly, but try to infer from what is available.

Format your response as markdown.
Include:
- Key Findings
- Supporting Details
- Comparison Tables (if applicable and data exists)
- Trends identified (if applicable)

Context:
{context}
"""),
            ("user", "{question}")
        ])

        chain = prompt | self.llm | StrOutputParser()
        
        analysis_result = await chain.ainvoke({
            "context": context_text,
            "question": topic
        })

        return {
            "status": "completed",
            "content": analysis_result,
            "sources": [d.metadata.get("source") for d in docs]
        }
