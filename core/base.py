from abc import ABC, abstractmethod
from typing import List, Optional
from .ir_models import CodeAtlasIR

class BaseFrameworkDetector(ABC):
    @abstractmethod
    def detect(self, files: List[str]) -> Optional[str]:
        """
        Scans a list of repository files to detect if this specific framework is used.
        Returns the framework name (e.g., 'fastapi') if detected, or None.
        """
        pass

class BaseLanguageAdapter(ABC):
    @abstractmethod
    def generate_ir(self, tree_sitter_ast, filepath: str) -> CodeAtlasIR:
        """
        Parses a language-specific tree-sitter AST and normalizes it into the generic CodeAtlas IR.
        """
        pass
