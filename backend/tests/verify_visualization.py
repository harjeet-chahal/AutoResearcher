import asyncio
import sys
import os
import logging
import shutil

# Ensure backend path is in python path
sys.path.append(os.getcwd())

logging.basicConfig(level=logging.INFO)

from app.agents.visualization_agent import VisualizationAgent
from app.models.task import ResearchStep, ResearchStepType

async def verify_vis():
    print("Initializing VisualizationAgent...")
    agent = VisualizationAgent()
    
    # Dummy Data
    step = ResearchStep(
        step_type=ResearchStepType.VISUALIZE,
        description="Visualize battery energy density",
        expected_output="Chart",
        params={
            "chart_type": "bar",
            "title": "Energy Density Comparison",
            "data": [
                {"Technology": "Li-Ion", "Energy Density (Wh/kg)": 250},
                {"Technology": "Solid State", "Energy Density (Wh/kg)": 450},
                {"Technology": "NiMH", "Energy Density (Wh/kg)": 100}
            ]
        }
    )
    
    print(f"Executing visualization step: {step.description}")
    try:
        result = await agent.execute_step(step)
        
        print(f"Status: {result['status']}")
        if "image_path" in result:
             print(f"Image Path: {result['image_path']}")
             print(f"Local Path: {result['local_path']}")
             
             if os.path.exists(result['local_path']):
                 print("File successfully created.")
             else:
                 print("Error: File not found.")
                 sys.exit(1)
        else:
            print(f"Error Result: {result}")
            sys.exit(1)
        
        print("Verification passed!")
    except Exception as e:
        print(f"Verification failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(verify_vis())
