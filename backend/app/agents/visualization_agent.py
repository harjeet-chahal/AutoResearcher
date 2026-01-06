import logging
import os
import uuid
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, Any, List
from app.models.task import ResearchStep

logger = logging.getLogger(__name__)

# Ensure static directory exists
STATIC_DIR = os.path.join(os.getcwd(), "app", "static", "visuals")
os.makedirs(STATIC_DIR, exist_ok=True)

class VisualizationAgent:
    """
    Agent responsible for generating charts from data.
    """
    def __init__(self):
        pass

    async def execute_step(self, step: ResearchStep) -> Dict[str, Any]:
        """
        Executes a 'visualize' step.
        Expects 'data' and 'chart_type' in params.
        """
        if step.step_type != "visualize":
            raise ValueError(f"VisualizationAgent received incorrect step type: {step.step_type}")

        data = step.params.get("data")
        chart_type = step.params.get("chart_type", "bar")
        title = step.params.get("title", "Data Visualization")
        
        if not data:
            logger.warning("No data provided for visualization.")
            return {"status": "failed", "error": "No data"}

        try:
            # Generate Chart
            image_path = self._generate_chart(data, chart_type, title)
            
            # Return web-accessible path (assuming /static mount)
            # We return the absolute path for internal use and relative for API
            filename = os.path.basename(image_path)
            
            return {
                "status": "completed",
                "image_path": f"/static/visuals/{filename}",
                "local_path": image_path
            }
        except Exception as e:
            logger.error(f"Visualization failed: {e}")
            return {"status": "failed", "error": str(e)}

    def _generate_chart(self, data: List[Dict[str, Any]], chart_type: str, title: str) -> str:
        """
        Generates a matplotlib chart and saves it.
        Returns absolute file path.
        """
        df = pd.DataFrame(data)
        
        plt.figure(figsize=(10, 6))
        
        # Simple heuristic: First column is X, remaining are Y
        if len(df.columns) < 2:
            raise ValueError("Data must have at least 2 columns")
            
        x_col = df.columns[0]
        y_cols = df.columns[1:]
        
        if chart_type == "bar":
            df.plot(x=x_col, kind='bar', ax=plt.gca())
        elif chart_type == "line":
            df.plot(x=x_col, kind='line', ax=plt.gca())
        elif chart_type == "scatter":
            df.plot(x=x_col, kind='scatter', y=y_cols[0], ax=plt.gca())
        else:
             # Default to bar
             df.plot(x=x_col, kind='bar', ax=plt.gca())
             
        plt.title(title)
        plt.tight_layout()
        
        # Save
        filename = f"{uuid.uuid4()}.png"
        filepath = os.path.join(STATIC_DIR, filename)
        plt.savefig(filepath)
        plt.close()
        
        logger.info(f"Chart saved to {filepath}")
        return filepath
