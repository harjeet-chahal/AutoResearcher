from enum import Enum
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
from pydantic import BaseModel, Field

class ResearchStepType(str, Enum):
    SEARCH = "search"
    EXTRACT = "extract"
    ANALYZE = "analyze"
    VISUALIZE = "visualize"
    REPORT = "report"

class ResearchStep(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    step_type: ResearchStepType
    description: str = Field(..., description="Detailed description of what this step should achieve")
    expected_output: str = Field(..., description="What this step will produce")
    params: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional parameters for the agent")

class ResearchPlan(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    topic: str
    steps: List[ResearchStep]
    created_at: str = Field(default_factory=lambda: "") # We'll handle datetime later or formatted string
    
    class Config:
        json_schema_extra = {
            "example": {
                "topic": "Quantum Computing",
                "steps": [
                    {"step_type": "search", "description": "Search for recent breakthroughs", "expected_output": "List of URLs"},
                    {"step_type": "analyze", "description": "Summarize key findings", "expected_output": "Summary text"}
                ]
            }
        }
