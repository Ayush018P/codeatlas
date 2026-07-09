from pydantic import BaseModel, Field
from typing import List, Optional

class IRNode(BaseModel):
    id: str = Field(description="Unique identifier for the node (e.g., UUID or deterministic hash)")
    type: str = Field(description="Node type: API_ROUTE, SERVICE, REPOSITORY, FUNCTION, CLASS, MODEL, TABLE")
    name: str = Field(description="Human-readable name of the node")
    language: str = Field(description="Programming language, e.g., 'python'")
    framework: Optional[str] = Field(default=None, description="Framework if applicable, e.g., 'fastapi'")
    filepath: str = Field(description="Relative path to the file containing this node")
    line_start: int = Field(description="Starting line number")
    line_end: int = Field(description="Ending line number")

class IREdge(BaseModel):
    source_id: str = Field(description="ID of the source node")
    target_id: str = Field(description="ID of the target node")
    type: str = Field(description="Edge type: CALLS, READS, WRITES, IMPORTS, INHERITS, USES, RETURNS")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score from 0.0 to 1.0 (1.0 = statically resolved)")

class CodeAtlasIR(BaseModel):
    nodes: List[IRNode]
    edges: List[IREdge]
