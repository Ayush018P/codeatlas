from fastapi.testclient import TestClient
from api.main import app, graph_engine
from core.ir_models import CodeAtlasIR, IRNode, IREdge

client = TestClient(app)

def test_analyze_endpoint_invalid_path():
    response = client.post("/api/v1/analyze", json={"repo_path": "/invalid/path/123"})
    assert response.status_code == 404

def test_analyze_endpoint_valid_path():
    # We can test against our dummy_app
    response = client.post("/api/v1/analyze", json={"repo_path": "dummy_app"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["nodes_extracted"] == 3
    assert data["edges_extracted"] == 1

def test_blast_radius_endpoint():
    # Since the previous test loaded dummy_app into the global graph_engine,
    # we can query it directly. First we need to find the ID of helper_function.
    
    # Actually, relying on state between tests is bad practice.
    # Let's manually inject a mock graph into the singleton for this test.
    nodes = [
        IRNode(id="RouteA", type="API_ROUTE", name="route_a", language="python", filepath="a.py", line_start=1, line_end=2),
        IRNode(id="ServiceB", type="SERVICE", name="service_b", language="python", filepath="b.py", line_start=1, line_end=2)
    ]
    edges = [
        IREdge(source_id="RouteA", target_id="ServiceB", type="CALLS", confidence=1.0)
    ]
    graph_engine.build_from_ir(CodeAtlasIR(nodes=nodes, edges=edges))
    
    # Query blast radius for ServiceB
    response = client.get("/api/v1/blast-radius/ServiceB")
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert data["impacted_nodes_count"] == 1
    assert data["impacted_nodes"][0]["id"] == "RouteA"

def test_blast_radius_not_found():
    response = client.get("/api/v1/blast-radius/UnknownNode123")
    assert response.status_code == 404
