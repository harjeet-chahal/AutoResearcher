import logging
from typing import Optional
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import PydanticOutputParser
from app.models.task import ResearchPlan, ResearchStep, ResearchStepType
from app.config.settings import settings

logger = logging.getLogger(__name__)

class PlannerAgent:
    """
    Agent responsible for breaking down a high-level research topic
    into a structured plan of executable steps.
    """
    
    def __init__(self, model_name: str = "gpt-4-turbo-preview"):
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=0,
            openai_api_key=settings.OPENAI_API_KEY if hasattr(settings, 'OPENAI_API_KEY') else "sk-mock-key" # Fallback for now
        )
        self.parser = PydanticOutputParser(pydantic_object=ResearchPlan)
        
    async def create_plan(self, topic: str) -> ResearchPlan:
        """
        Generates a research plan for the given topic.
        
        Args:
            topic: The user's research query.
            
        Returns:
            ResearchPlan: structured plan with steps.
        """
        try:
            logger.info(f"Generating plan for topic: {topic}")
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert Research Planner for an autonomous AI system.
Your goal is to break down a complex user query into a logical, sequential research plan.

The available step types are:
- 'search': Find information on the web.
- 'extract': Read specific URLs or documents.
- 'analyze': Synthesize information, find contradictions, or answer specific questions.
- 'visualize': Generate charts or graphs for data found.
- 'report': Compile everything into a final document.

Rules:
1. Always start with 'search' to gather context.
2. Follow up with 'extract' if deep reading is needed.
3. Use 'analyze' to consolidate findings.
4. Include 'visualize' if the topic implies data trends (e.g. "market growth", "statistics").
5. Always end with 'report'.
6. Keep the plan efficient (max 5-7 steps).

{format_instructions}
"""),
                ("user", "{topic}")
            ])
            
            # Inject format instructions
            messages = prompt.format_messages(
                topic=topic,
                format_instructions=self.parser.get_format_instructions()
            )
            
            # Execute LLM
            response = await self.llm.ainvoke(messages)
            
            # Parse output
            plan: ResearchPlan = self.parser.parse(response.content)
            
            # Ensure topic is set correctly if LLM hallucinates it
            plan.topic = topic
            
            logger.info(f"Plan generated with {len(plan.steps)} steps.")
            return plan
            
        except Exception as e:
            logger.error(f"Error generating plan: {e}")
            # Fallback plan in case of complete failure
            return self._create_fallback_plan(topic, str(e))

    def _create_fallback_plan(self, topic: str, error: str) -> ResearchPlan:
        """Creates a safe fallback plan if the LLM fails."""
        logger.warning("Using fallback plan.")
        return ResearchPlan(
            topic=topic,
            steps=[
                ResearchStep(
                    step_type=ResearchStepType.SEARCH,
                    description=f"Initial search for {topic}",
                    expected_output="Search results"
                ),
                ResearchStep(
                    step_type=ResearchStepType.REPORT,
                    description="Generate report from available info",
                    expected_output="Error report"
                )
            ]
        )
