import networkx as nx
from typing import List, Set, Dict, Any
from core.ir_models import CodeAtlasIR, IRNode, IREdge

class CodeAtlasGraph:
    """
    In-memory graph representation of a parsed repository using NetworkX.
    This class handles the ingestion of generic CodeAtlasIR and provides
    traversal algorithms for features like Blast Radius.
    """
    
    def __init__(self):
        self.graph = nx.DiGraph()

    def build_from_ir(self, ir: CodeAtlasIR):
        """
        Loads the generic CodeAtlas IR into the NetworkX Directed Graph.
        """
        # Add Nodes
        for node in ir.nodes:
            self.graph.add_node(
                node.id,
                type=node.type,
                name=node.name,
                language=node.language,
                framework=node.framework,
                filepath=node.filepath,
                line_start=node.line_start,
                line_end=node.line_end
            )
            
        # Add Edges
        for edge in ir.edges:
            self.graph.add_edge(
                edge.source_id,
                edge.target_id,
                type=edge.type,
                confidence=edge.confidence
            )

    def get_blast_radius(self, node_id: str, max_depth: int = -1) -> List[Dict[str, Any]]:
        """
        Calculates the Blast Radius: What other nodes break if 'node_id' changes?
        In a directed dependency graph (A CALLS B), if B changes, A breaks.
        Therefore, we must traverse the graph backwards (predecessors) from the target node.
        """
        if node_id not in self.graph:
            raise ValueError(f"Node ID {node_id} not found in the graph.")

        impacted_nodes = []
        
        # Traverse predecessors (nodes that point TO our target node)
        # Using BFS to calculate depth/distance
        visited = {node_id}
        queue = [(node_id, 0)]  # (current_node, current_depth)
        
        while queue:
            current, depth = queue.pop(0)
            
            # Stop if we exceed max depth (unless max_depth is -1 for infinite)
            if max_depth != -1 and depth > max_depth:
                continue
                
            for predecessor in self.graph.predecessors(current):
                if predecessor not in visited:
                    visited.add(predecessor)
                    queue.append((predecessor, depth + 1))
                    
                    # Fetch node data for the payload
                    node_data = self.graph.nodes[predecessor]
                    impacted_nodes.append({
                        "id": predecessor,
                        "name": node_data.get("name"),
                        "type": node_data.get("type"),
                        "filepath": node_data.get("filepath"),
                        "impact_depth": depth + 1
                    })
                    
        return impacted_nodes
