import tree_sitter_python as tspython
from tree_sitter import Language, Parser
from core.ir_models import IRNode, IREdge
from core.base import BaseLanguageAdapter
from typing import List, Dict
import uuid

class PythonAdapter(BaseLanguageAdapter):
    def __init__(self):
        self.language = Language(tspython.language())
        self.parser = Parser(self.language)

    def parse_nodes(self, source_code: bytes, filepath: str) -> List[IRNode]:
        tree = self.parser.parse(source_code)
        nodes = []
        
        def extract_nodes(node):
            if node.type == 'class_definition':
                name_node = node.child_by_field_name('name')
                if name_node:
                    name = source_code[name_node.start_byte:name_node.end_byte].decode('utf8')
                    node_id = str(uuid.uuid4())
                    
                    node_type = "CLASS"
                    if "services" in filepath or "Service" in name: node_type = "SERVICE"
                    elif "repositories" in filepath or "Repository" in name: node_type = "REPOSITORY"
                    elif "models" in filepath or "Model" in name: node_type = "MODEL"
                        
                    nodes.append(IRNode(
                        id=node_id, type=node_type, name=name, language="python",
                        filepath=filepath, line_start=node.start_point[0]+1, line_end=node.end_point[0]+1
                    ))

            elif node.type == 'function_definition':
                name_node = node.child_by_field_name('name')
                if name_node:
                    name = source_code[name_node.start_byte:name_node.end_byte].decode('utf8')
                    nodes.append(IRNode(
                        id=str(uuid.uuid4()), type="FUNCTION", name=name, language="python",
                        filepath=filepath, line_start=node.start_point[0]+1, line_end=node.end_point[0]+1
                    ))
                    
            elif node.type == 'decorated_definition':
                func_node = None
                is_api_route = False
                for child in node.children:
                    if child.type == 'function_definition': func_node = child
                    elif child.type == 'decorator': is_api_route = True
                
                if func_node and is_api_route:
                    name_node = func_node.child_by_field_name('name')
                    if name_node:
                        name = source_code[name_node.start_byte:name_node.end_byte].decode('utf8')
                        nodes.append(IRNode(
                            id=str(uuid.uuid4()), type="API_ROUTE", name=name, language="python", framework="fastapi",
                            filepath=filepath, line_start=node.start_point[0]+1, line_end=node.end_point[0]+1
                        ))
                return

            for child in node.children:
                extract_nodes(child)
                
        extract_nodes(tree.root_node)
        return nodes

    def parse_edges(self, source_code: bytes, filepath: str, global_node_lookup: Dict[str, str]) -> List[IREdge]:
        tree = self.parser.parse(source_code)
        edges = []
        
        def extract_edges(node, current_context_id=None):
            if node.type in ['class_definition', 'function_definition', 'decorated_definition']:
                name_node = None
                if node.type == 'decorated_definition':
                    for child in node.children:
                        if child.type == 'function_definition':
                            name_node = child.child_by_field_name('name')
                            break
                else:
                    name_node = node.child_by_field_name('name')
                
                if name_node:
                    name = source_code[name_node.start_byte:name_node.end_byte].decode('utf8')
                    current_context_id = global_node_lookup.get(name)

            elif node.type == 'call' and current_context_id:
                func_name_node = node.child_by_field_name('function')
                if func_name_node:
                    called_name = source_code[func_name_node.start_byte:func_name_node.end_byte].decode('utf8')
                    if called_name in global_node_lookup:
                        edges.append(IREdge(
                            source_id=current_context_id, target_id=global_node_lookup[called_name],
                            type="CALLS", confidence=1.0
                        ))
                    else:
                        parts = called_name.split('.')
                        if parts[-1] in global_node_lookup:
                            edges.append(IREdge(
                                source_id=current_context_id, target_id=global_node_lookup[parts[-1]],
                                type="CALLS", confidence=0.8
                            ))

            for child in node.children:
                extract_edges(child, current_context_id)

        extract_edges(tree.root_node)
        return edges
