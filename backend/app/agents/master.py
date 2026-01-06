import logging
import json
import asyncio
from typing import Dict, Any, List
import uuid

from app.models.task import ResearchPlan, ResearchStep, ResearchStepType
from app.agents.planner_agent import PlannerAgent
from app.agents.search_agent import SearchAgent
from app.agents.extraction_agent import ExtractionAgent
from app.agents.analysis_agent import AnalysisAgent
from app.agents.visualization_agent import VisualizationAgent
from app.agents.report_agent import ReportAgent
from app.config.settings import settings

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

logger = logging.getLogger(__name__)

class MasterAgent:
    def __init__(self):
        self.planner = PlannerAgent()
        self.searcher = SearchAgent()
        self.extractor = ExtractionAgent()
        self.analyst = AnalysisAgent()
        self.visualizer = VisualizationAgent()
        self.reporter = ReportAgent()
        
        # Helper LLM for data extraction
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo", # Cheaper model for this util task
            temperature=0,
            openai_api_key=settings.OPENAI_API_KEY
        )

    async def run(self, query: str, update_callback=None) -> Dict[str, Any]:
        """
        Runs the full research pipeline.
        update_callback(str): Optional async function to report status.
        """
        async def report(msg):
            logger.info(msg)
            if update_callback:
                await update_callback(msg)

        try:
            # 1. Plan
            await report(f"Planning research for: {query}")
            plan: ResearchPlan = await self.planner.create_plan(query)
            await report(f"Plan created with {len(plan.steps)} steps.")

            context = {
                "user_query": query,
                "analysis_results": [],
                "images": []
            }

            # 2. Execute Steps
            for step in plan.steps:
                await report(f"Executing step: {step.step_type.value} - {step.description}")
                
                result = await self._execute_single_step(step, context, report)
                
                if step.step_type == ResearchStepType.REPORT and result:
                    return result
            
            # If no report step, return summary
            return {"status": "completed", "summary": "Steps finished but no final report generated."}
            
        except Exception as e:
            logger.error(f"MasterAgent execution failed: {e}")
            await report(f"Error: {e}")
            return {"status": "failed", "error": str(e)}

    async def _execute_single_step(self, step: ResearchStep, context: Dict[str, Any], report_func) -> Any:
        """
        Executes a single research step and updates context.
        """
        if step.step_type == ResearchStepType.SEARCH:
            res = await self.searcher.execute_step(step)
            found_urls = [r.url for r in res.get("results", [])]
            context["latest_urls"] = found_urls
            await report_func(f"Found {len(found_urls)} sources.")
            return res
        
        elif step.step_type == ResearchStepType.EXTRACT:
            # Inject URLs
            if "urls" not in step.params or not step.params["urls"]:
                step.params["urls"] = context.get("latest_urls", [])
            
            if not step.params["urls"]:
                await report_func("Skipping extraction: No URLs found.")
                return None
                
            res = await self.extractor.execute_step(step)
            await report_func(f"Extracted {res.get('chunks_generated', 0)} chunks.")
            return res
        
        elif step.step_type == ResearchStepType.ANALYZE:
            res = await self.analyst.execute_step(step)
            context["analysis_results"].append(res["content"])
            context["latest_analysis"] = res["content"]
            result_preview = res['content'][:100] + "..." if len(res['content']) > 100 else res['content']
            await report_func(f"Analysis complete: {result_preview}")
            return res
        
        elif step.step_type == ResearchStepType.VISUALIZE:
            latest_text = context.get("latest_analysis", "")
            if latest_text:
                chart_data = await self._extract_data_for_chart(latest_text, step.description)
                if chart_data:
                    step.params["data"] = chart_data
                    if "chart_type" not in step.params:
                        step.params["chart_type"] = "bar"
                    
                    res = await self.visualizer.execute_step(step)
                    if res.get("status") == "completed":
                        context["images"].append(res["local_path"])
                        await report_func(f"Generated chart at {res['local_path']}")
                        return res
            return None
        
        elif step.step_type == ResearchStepType.REPORT:
            step.params["sections"] = context["analysis_results"]
            step.params["images"] = context["images"]
            
            # Use query from context if title is missing
            if "title" not in step.params:
                step.params["title"] = f"Research Report: {context.get('user_query', 'AutoResearcher')}"
                
            res = await self.reporter.execute_step(step)
            await report_func("Report generated successfully.")
            return res
            
        return None

    async def _extract_data_for_chart(self, text: str, query: str) -> List[Dict[str, Any]]:
        """
        Uses LLM to extract JSON data from text for visualization.
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a Data Extractor.
Extract numerical data from the text that is relevant to the user's visualization request.
Format as a JSON list of dictionaries, where keys are categories/labels and values are numbers.
Example: [{"Year": "2020", "Value": 10}, {"Year": "2021", "Value": 20}]
If no relevant data found, return empty list [].
"""),
            ("user", f"Request: {query}\n\nText: {text}")
        ])
        
        chain = prompt | self.llm | JsonOutputParser()
        try:
            return await chain.ainvoke({"query": query, "text": text})
        except Exception as e:
            logger.error(f"Data extraction failed: {e}")
            return []
