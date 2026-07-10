import os
from typing import Dict
from core.ir_models import CodeAtlasIR
from parsers.python_adapter import PythonAdapter

class CodeAtlasOrchestrator:
    """
    Coordinates the parsing of an entire repository directory.
    Implements a two-pass architecture to resolve cross-file dependencies.
    """
    def __init__(self, repo_path: str):
        self.repo_path = repo_path
        self.adapter = PythonAdapter()
        self.global_nodes = []
        self.global_edges = []
        self.node_lookup: Dict[str, str] = {} # name -> id

    def analyze(self) -> CodeAtlasIR:
        py_files = []
        for root, _, files in os.walk(self.repo_path):
            if ".venv" in root or "__pycache__" in root or ".git" in root or "tests" in root: 
                continue
            for file in files:
                if file.endswith(".py"):
                    py_files.append(os.path.join(root, file))

        # PASS 1: Extract all structural nodes across all files
        for filepath in py_files:
            with open(filepath, "rb") as f:
                source = f.read()
            nodes = self.adapter.parse_nodes(source, filepath)
            self.global_nodes.extend(nodes)
            for n in nodes:
                self.node_lookup[n.name] = n.id

        # PASS 2: Extract all relationship edges using global repository context
        for filepath in py_files:
            with open(filepath, "rb") as f:
                source = f.read()
            edges = self.adapter.parse_edges(source, filepath, self.node_lookup)
            self.global_edges.extend(edges)

        return CodeAtlasIR(nodes=self.global_nodes, edges=self.global_edges)
