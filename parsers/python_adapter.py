import tree_sitter_python as tspython
from tree_sitter import Language, Parser
from core.ir_models import CodeAtlasIR, IRNode, IREdge
from core.base import BaseLanguageAdapter
import uuid

class PythonAdapter(BaseLanguageAdapter):
    def __init__(self):
        self.language = Language(tspython.language())
        self.parser = Parser(self.language)

    def generate_ir(self, source_code: bytes, filepath: str) -> CodeAtlasIR:
        tree = self.parser.parse(source_code)
        nodes = []
        edges = []
        
        # Lookups to resolve edges later
        node_lookup = {}  # name -> id
        
        def extract_nodes(node):
            # Detect Classes (SERVICE, REPOSITORY, MODEL, SCHEMA, CLASS)
            if node.type == 'class_definition':
                name_node = node.child_by_field_name('name')
                if name_node:
                    name = source_code[name_node.start_byte:name_node.end_byte].decode('utf8')
                    node_id = str(uuid.uuid4())
                    
                    # Infer type based on filepath or name (as per Graph Spec)
                    node_type = "CLASS"
                    if "services" in filepath or "Service" in name:
                        node_type = "SERVICE"
                    elif "repositories" in filepath or "Repository" in name:
                        node_type = "REPOSITORY"
                    elif "models" in filepath or "Model" in name:
                        node_type = "MODEL"
                    elif "schemas" in filepath or "Schema" in name:
                        node_type = "SCHEMA"
                        
                    ir_node = IRNode(
                        id=node_id, type=node_type, name=name, language="python",
                        filepath=filepath, line_start=node.start_point[0] + 1, line_end=node.end_point[0] + 1
                    )
                    nodes.append(ir_node)
                    node_lookup[name] = node_id

            # Detect Standard Functions
            elif node.type == 'function_definition':
                name_node = node.child_by_field_name('name')
                if name_node:
                    name = source_code[name_node.start_byte:name_node.end_byte].decode('utf8')
                    node_id = str(uuid.uuid4())
                    
                    ir_node = IRNode(
                        id=node_id, type="FUNCTION", name=name, language="python",
                        filepath=filepath, line_start=node.start_point[0] + 1, line_end=node.end_point[0] + 1
                    )
                    nodes.append(ir_node)
                    node_lookup[name] = node_id
                    
            # Detect API Routes (Decorators)
            elif node.type == 'decorated_definition':
                func_node = None
                is_api_route = False
                for child in node.children:
                    if child.type == 'function_definition':
                        func_node = child
                    elif child.type == 'decorator':
                        # In FastAPI, decorators look like @app.get or @router.post
                        is_api_route = True
                
                if func_node and is_api_route:
                    name_node = func_node.child_by_field_name('name')
                    if name_node:
                        name = source_code[name_node.start_byte:name_node.end_byte].decode('utf8')
                        node_id = str(uuid.uuid4())
                        
                        ir_node = IRNode(
                            id=node_id, type="API_ROUTE", name=name, language="python", framework="fastapi",
                            filepath=filepath, line_start=node.start_point[0] + 1, line_end=node.end_point[0] + 1
                        )
                        nodes.append(ir_node)
                        node_lookup[name] = node_id
                return # Prevent parsing the inner function again

            for child in node.children:
                extract_nodes(child)
                
        extract_nodes(tree.root_node)

        # PASS 2: Extract Edges (Calls, Imports)
        def extract_edges(node, current_context_id=None):
            # Update context if we enter a class, function, or route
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
                    current_context_id = node_lookup.get(name)

            # Detect Function Calls
            elif node.type == 'call' and current_context_id:
                func_name_node = node.child_by_field_name('function')
                if func_name_node:
                    called_name = source_code[func_name_node.start_byte:func_name_node.end_byte].decode('utf8')
                    # If it's a method call like `db.query`, take the `query` part or the whole thing
                    # For simplicity in V1, if the exact name exists in our parsed nodes, it's a CALLS edge
                    if called_name in node_lookup:
                        edges.append(IREdge(
                            source_id=current_context_id, target_id=node_lookup[called_name],
                            type="CALLS", confidence=1.0
                        ))
                    else:
                        # Handle attribute calls (e.g. self.helper_function -> helper_function)
                        parts = called_name.split('.')
                        if parts[-1] in node_lookup:
                            edges.append(IREdge(
                                source_id=current_context_id, target_id=node_lookup[parts[-1]],
                                type="CALLS", confidence=0.8 # Lower confidence for dynamic resolution
                            ))

            for child in node.children:
                extract_edges(child, current_context_id)

        extract_edges(tree.root_node)
        
        return CodeAtlasIR(nodes=nodes, edges=edges)
