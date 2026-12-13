from fastapi import FastAPI

app = FastAPI(title="AI Wheel Inspection System")

@app.get("/api/health")
def health():
    return {"status": "ok"}
