import logging
import os
import json
from typing import Dict, Any, List
from app.models.task import ResearchStep
from app.report.pdf_generator import PDFGenerator

logger = logging.getLogger(__name__)

STATIC_REPORTS_DIR = os.path.join(os.getcwd(), "app", "static", "reports")

class ReportAgent:
    """
    Agent responsible for compiling findings into a final report.
    """
    def __init__(self):
        self.pdf_generator = PDFGenerator(output_dir=STATIC_REPORTS_DIR)

    async def execute_step(self, step: ResearchStep) -> Dict[str, Any]:
        """
        Executes a 'report' step.
        Expects 'sections' (dict or list) and 'images' (list) in params.
        """
        if step.step_type != "report":
            raise ValueError(f"ReportAgent received incorrect step type: {step.step_type}")

        title = step.params.get("title", "Research Report")
        sections = step.params.get("sections", [])
        images = step.params.get("images", [])
        
        # Compile Markdown
        markdown_content = f"# {title}\n\n"
        
        if isinstance(sections, list):
            for section in sections:
                if isinstance(section, dict):
                     markdown_content += f"## {section.get('heading', 'Section')}\n\n"
                     markdown_content += f"{section.get('content', '')}\n\n"
                else:
                    markdown_content += f"{section}\n\n"
        elif isinstance(sections, str):
            markdown_content += sections
            
        logger.info(f"Generating report: {title}")
        
        # Generate PDF
        try:
            pdf_path = self.pdf_generator.generate(title, markdown_content, images)
            pdf_filename = os.path.basename(pdf_path)
            pdf_url = f"/static/reports/{pdf_filename}"
        except Exception as e:
            logger.error(f"PDF generation failed: {e}")
            pdf_url = None

        return {
            "status": "completed",
            "report_content": markdown_content,
            "pdf_url": pdf_url,
            "images_included": len(images)
        }
