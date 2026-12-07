
from fastapi import FastAPI
from workers import asgi

app = FastAPI(
    title="DLH NEXUS AGENT",
    version="0.1.0"
)

@app.get("/")
async def home():
    return {
        "name": "DLH NEXUS AGENT",
        "version": "0.1.0",
        "status": "online"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

Default = asgi.entrypoint(app)
