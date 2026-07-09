from fastapi import FastAPI

app = FastAPI()

def helper_function():
    print("Doing work")

@app.get("/users")
def get_users():
    helper_function()
    return {"users": ["Alice", "Bob"]}

@app.post("/users")
def create_user():
    return {"status": "created"}
