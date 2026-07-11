from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
from core.orchestrator import CodeAtlasOrchestrator
from core.graph_builder import CodeAtlasGraph
import os

app = FastAPI(title="CodeAtlas Action Dashboard API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global singleton for the graph engine (for V1 simplicity)
graph_engine = CodeAtlasGraph()

class AnalyzeRequest(BaseModel):
    repo_path: str

@app.post("/api/v1/analyze")
def analyze_repository(request: AnalyzeRequest):
    """
    Triggers the orchestration pipeline to parse a repository and load it into the Graph Engine.
    """
    if not os.path.exists(request.repo_path):
        raise HTTPException(status_code=404, detail="Repository path does not exist.")
        
    try:
        orchestrator = CodeAtlasOrchestrator(request.repo_path)
        global_ir = orchestrator.analyze()
        
        # Load into the NetworkX engine
        graph_engine.build_from_ir(global_ir)
        
        return {
            "status": "success",
            "message": "Repository analyzed successfully.",
            "nodes_extracted": len(global_ir.nodes),
            "edges_extracted": len(global_ir.edges)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/blast-radius/{node_id}")
def get_blast_radius(node_id: str, max_depth: int = -1):
    """
    Queries the Graph Engine for the Blast Radius of a given node ID.
    """
    try:
        impact = graph_engine.get_blast_radius(node_id, max_depth=max_depth)
        return {
            "status": "success",
            "node_id": node_id,
            "impacted_nodes_count": len(impact),
            "impacted_nodes": impact
        }
    except ValueError as e:
        # Node not found in graph
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
