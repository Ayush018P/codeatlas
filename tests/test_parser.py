from parsers.python_adapter import PythonAdapter

def test_python_adapter_detects_classes_and_services():
    source_code = b"""
class UserService:
    def create_user(self):
        db_insert()

def db_insert():
    pass
    """
    adapter = PythonAdapter()
    nodes = adapter.parse_nodes(source_code, "app/services/user_service.py")
    
    assert len(nodes) == 3, f"Expected 3 nodes, got {len(nodes)}"
    node_types = [n.type for n in nodes]
    node_names = [n.name for n in nodes]
    
    assert "SERVICE" in node_types
    assert "UserService" in node_names
    assert "create_user" in node_names
    assert "db_insert" in node_names
    
    # Global context lookup
    node_lookup = {n.name: n.id for n in nodes}
    
    edges = adapter.parse_edges(source_code, "app/services/user_service.py", node_lookup)
    assert len(edges) == 1, "Expected 1 edge (create_user -> db_insert)"
    assert edges[0].type == "CALLS"
    assert edges[0].confidence == 1.0

def test_python_adapter_detects_api_routes():
    source_code = b"""
@app.post("/login")
def login_route():
    pass
    """
    adapter = PythonAdapter()
    nodes = adapter.parse_nodes(source_code, "app/api/auth.py")
    
    assert len(nodes) == 1
    assert nodes[0].type == "API_ROUTE"
    assert nodes[0].framework == "fastapi"
    assert nodes[0].name == "login_route"
