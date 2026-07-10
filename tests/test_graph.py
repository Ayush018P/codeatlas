from core.graph_builder import CodeAtlasGraph
from core.ir_models import CodeAtlasIR, IRNode, IREdge

def test_blast_radius_traversal():
    # Setup mock nodes
    nodes = [
        IRNode(id="RouteA", type="API_ROUTE", name="route_a", language="python", filepath="a.py", line_start=1, line_end=2),
        IRNode(id="ServiceB", type="SERVICE", name="service_b", language="python", filepath="b.py", line_start=1, line_end=2),
        IRNode(id="RepoC", type="REPOSITORY", name="repo_c", language="python", filepath="c.py", line_start=1, line_end=2)
    ]
    # RouteA CALLS ServiceB, ServiceB CALLS RepoC
    edges = [
        IREdge(source_id="RouteA", target_id="ServiceB", type="CALLS", confidence=1.0),
        IREdge(source_id="ServiceB", target_id="RepoC", type="CALLS", confidence=1.0)
    ]
    
    ir = CodeAtlasIR(nodes=nodes, edges=edges)
    graph = CodeAtlasGraph()
    graph.build_from_ir(ir)
    
    # Act: If RepoC changes, what breaks?
    impact = graph.get_blast_radius("RepoC")
    
    # Assert
    assert len(impact) == 2, "Both ServiceB and RouteA should be impacted by a change in RepoC"
    
    impact_ids = [n["id"] for n in impact]
    assert "ServiceB" in impact_ids
    assert "RouteA" in impact_ids
    
    # Assert depth distances
    for n in impact:
        if n["id"] == "ServiceB":
            assert n["impact_depth"] == 1
        elif n["id"] == "RouteA":
            assert n["impact_depth"] == 2
