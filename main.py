from parsers.python_adapter import PythonAdapter

def run_test():
    print("Initializing PythonAdapter...")
    adapter = PythonAdapter()
    
    print("Reading dummy_app/main.py...")
    with open("dummy_app/main.py", "rb") as f:
        source_code = f.read()

    print("Generating Generic IR...")
    ir = adapter.generate_ir(source_code, "dummy_app/main.py")
    
    print("\n--- CodeAtlas IR JSON Output ---\n")
    print(ir.model_dump_json(indent=2))

if __name__ == "__main__":
    run_test()
