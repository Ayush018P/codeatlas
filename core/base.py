from abc import ABC, abstractmethod
from typing import List, Optional, Dict
from .ir_models import CodeAtlasIR, IRNode, IREdge

class BaseFrameworkDetector(ABC):
    @abstractmethod
    def detect(self, files: List[str]) -> Optional[str]:
        pass

class BaseLanguageAdapter(ABC):
    @abstractmethod
    def parse_nodes(self, source_code: bytes, filepath: str) -> List[IRNode]:
        """Pass 1: Extracts structural nodes (Classes, Functions, Routes)"""
        pass
        
    @abstractmethod
    def parse_edges(self, source_code: bytes, filepath: str, global_node_lookup: Dict[str, str]) -> List[IREdge]:
        """Pass 2: Extracts dependency edges (Calls, Imports) using global repository context"""
        pass
