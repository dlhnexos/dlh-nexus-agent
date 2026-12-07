
import json

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from workers import asgi, env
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
async def chat(request: ChatRequest):

    api_key = getattr(env, "GROQ_API_KEY", None)

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="AI API key is not configured"
        )

    payload = {
        "model": "openai/gpt-oss-20b",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are DLH NEXUS AGENT, "
                    "an intelligent and helpful AI assistant. "
                    "Give accurate and clear answers."
                )
            },
            {
                "role": "user",
                "content": request.message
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

        data = await response.json()

        return {
            "reply": data.choices[0].message.content
        }

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to AI service"
        )

Default = asgi.entrypoint(app)

