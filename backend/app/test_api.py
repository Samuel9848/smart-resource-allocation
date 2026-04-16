from fastapi import FastAPI
import uvicorn

app = FastAPI(title="Smart Resource Allocation")

@app.get("/")
def root():
    return {"message": "Smart Resource Allocation System is Running!", "status": "active"}

@app.get("/health")
def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    print("🚀 Server starting...")
    print("📖 Visit http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
