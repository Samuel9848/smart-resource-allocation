from fastapi import FastAPI
import uvicorn

app = FastAPI(title="Smart Resource Allocation")

@app.get("/")
def root():
    return {"message": "Server is running!", "status": "active"}

@app.get("/api/test")
def test():
    return {"success": True, "message": "API is working"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
