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
    ir = adapter.generate_ir(source_code, "app/services/user_service.py")
    
    # Assert nodes
    assert len(ir.nodes) == 3, f"Expected 3 nodes, got {len(ir.nodes)}"
    node_types = [n.type for n in ir.nodes]
    node_names = [n.name for n in ir.nodes]
    
    assert "SERVICE" in node_types
    assert "UserService" in node_names
    assert "create_user" in node_names
    assert "db_insert" in node_names
    
    # Assert edges
    assert len(ir.edges) == 1, "Expected 1 edge (create_user -> db_insert)"
    assert ir.edges[0].type == "CALLS"
    assert ir.edges[0].confidence == 1.0

def test_python_adapter_detects_api_routes():
    source_code = b"""
@app.post("/login")
def login_route():
    pass
    """
    adapter = PythonAdapter()
    ir = adapter.generate_ir(source_code, "app/api/auth.py")
    
    assert len(ir.nodes) == 1
    assert ir.nodes[0].type == "API_ROUTE"
    assert ir.nodes[0].framework == "fastapi"
    assert ir.nodes[0].name == "login_route"
