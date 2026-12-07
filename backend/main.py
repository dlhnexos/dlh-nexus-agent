
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="DLH NEXUS AGENT",
    version="0.1.0"
)

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {
        "name": "DLH NEXUS AGENT",
        "version": "0.1.0",
        "status": "online"
    }

@app.post("/chat")
def chat(request: ChatRequest):
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="AI API key is not configured"
        )

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are DLH NEXUS AGENT, "
                        "a helpful AI assistant. "
                        "Respond clearly and accurately."
                    )
                },
                {
                    "role": "user",
                    "content": request.message
                }
            ]
        )

        return {
            "reply": response.choices[0].message.content
        }

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI service request failed"
        )
