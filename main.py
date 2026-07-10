import json
from core.orchestrator import CodeAtlasOrchestrator
from core.graph_builder import CodeAtlasGraph

def main():
    print("[*] Running CodeAtlas Orchestrator on dummy_app...")
    orchestrator = CodeAtlasOrchestrator("dummy_app")
    global_ir = orchestrator.analyze()
    
    print(f"[+] Found {len(global_ir.nodes)} Nodes and {len(global_ir.edges)} Edges.")
    
    print("\n[*] Loading into NetworkX Graph Engine...")
    graph_engine = CodeAtlasGraph()
    graph_engine.build_from_ir(global_ir)
    
    # Find helper_function to test blast radius
    target_node = next((n for n in global_ir.nodes if n.name == "helper_function"), None)
    
    if target_node:
        print(f"\n[!] Calculating Blast Radius for {target_node.name} ({target_node.id})...")
        impact = graph_engine.get_blast_radius(target_node.id)
        
        print("\n--- Impacted Components ---")
        print(json.dumps(impact, indent=2))

if __name__ == "__main__":
    main()
