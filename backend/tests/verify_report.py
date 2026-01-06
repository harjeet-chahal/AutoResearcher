import asyncio
import sys
import os
import logging
import shutil

# Ensure backend path is in python path
sys.path.append(os.getcwd())

logging.basicConfig(level=logging.INFO)

from app.agents.report_agent import ReportAgent
from app.models.task import ResearchStep, ResearchStepType

async def verify_report():
    print("Initializing ReportAgent...")
    agent = ReportAgent()
    
    # Dummy Sections
    sections = [
        {"heading": "Introduction", "content": "Solid state batteries are promising."},
        {"heading": "Key Benefits", "content": "- Higher energy density\n- Safer operation"},
        "Conclusion: \nExpect commercialization by 2030."
    ]
    
    # We can try to use an existing image if we have one from the Vis agent test 
    # or just point to a dummy path (which the PDF generator handles gracefully by skipping)
    # Let's see if we can ls static/visuals first
    visuals_dir = os.path.join(os.getcwd(), "app", "static", "visuals")
    images = []
    if os.path.exists(visuals_dir):
        files = os.listdir(visuals_dir)
        if files:
            images = [os.path.join(visuals_dir, files[0])]
    
    step = ResearchStep(
        step_type=ResearchStepType.REPORT,
        description="Compile final report",
        expected_output="PDF",
        params={
            "title": "Solid State Battery Analysis",
            "sections": sections,
            "images": images
        }
    )
    
    print(f"Executing report step: {step.description}")
    try:
        result = await agent.execute_step(step)
        
        print(f"Status: {result['status']}")
        print(f"PDF URL: {result['pdf_url']}")
        
        if result['pdf_url']:
             pdf_path = os.path.join(os.getcwd(), "app", result['pdf_url'].lstrip('/'))
             print(f"Local PDF Path: {pdf_path}")
             if os.path.exists(pdf_path):
                 print("PDF successfully created.")
             else:
                 print("Error: PDF file not found at expected path.")
                 sys.exit(1)
        else:
            print("Error: PDF URL is None")
            sys.exit(1)
        
        print("Verification passed!")
    except Exception as e:
        print(f"Verification failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(verify_report())
