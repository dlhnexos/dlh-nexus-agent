
import json

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from workers import asgi
from js import fetch

app = FastAPI(
    title="DLH NEXUS AGENT",
    version="0.1.0"
)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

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

@app.post("/chat")
async def chat(data: ChatRequest, request: Request):

    api_key = request.scope["env"].GROQ_API_KEY

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="API key not configured"
        )

    payload = {
        "model": "openai/gpt-oss-20b",
        "messages": [
            {
                "role": "system",
                "content": "You are DLH NEXUS AGENT, a helpful AI assistant."
            },
            {
                "role": "user",
                "content": data.message
            }
        ],
        "max_completion_tokens": 800
    }

    try:
        response = await fetch(
            "https://api.groq.com/openai/v1/chat/completions",
            {
                "method": "POST",
                "headers": {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                "body": json.dumps(payload)
            }
        )

        if not response.ok:
            raise HTTPException(
                status_code=502,
                detail="AI service request failed"
            )

        result = json.loads(await response.text())

        return {
            "reply": result["choices"][0]["message"]["content"]
        }

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI connection failed"
        )

Default = asgi.entrypoint(app)


