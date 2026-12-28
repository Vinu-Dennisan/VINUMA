"""Vinuma cloud API. Provider credentials remain server-side."""
from __future__ import annotations
import hmac
import os
from pathlib import Path
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="Vinuma Cloud API", version="0.1.0")
app.mount("/assets", StaticFiles(directory=ROOT / "static"), name="assets")

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)

class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=40)

class ChatResponse(BaseModel):
    reply: str
    model: str

def require_access(authorization: str | None = Header(default=None)) -> None:
    expected = os.getenv("VINUMA_ACCESS_TOKEN", "")
    if not expected:
        raise HTTPException(status_code=503, detail="Cloud access is not configured yet.")
    supplied = authorization.removeprefix("Bearer ").strip() if authorization else ""
    if not hmac.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Invalid access token.")

@app.get("/")
async def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.get("/manifest.webmanifest")
async def manifest():
    return FileResponse(ROOT / "static" / "manifest.webmanifest", media_type="application/manifest+json")

@app.get("/sw.js")
async def service_worker():
    return FileResponse(ROOT / "static" / "sw.js", media_type="application/javascript")

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "vinuma-cloud"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, _: None = Depends(require_access)):
    api_key = os.getenv("AI_API_KEY", "")
    if not api_key:
        raise HTTPException(status_code=503, detail="AI provider is not configured.")
    base_url = os.getenv("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("AI_MODEL", "gpt-4o-mini")
    system = {
        "role": "system",
        "content": (
            "You are Vinuma, a helpful personal AI assistant. Be warm, honest, "
            "practical and privacy-conscious. Never claim to have performed an "
            "action on the user's device unless a connected tool actually did it."
        ),
    }
    body = {"model": model, "messages": [system] + [m.model_dump() for m in payload.messages],
            "temperature": 0.6}
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=body,
            )
            response.raise_for_status()
            data = response.json()
            reply = data["choices"][0]["message"]["content"]
            if not isinstance(reply, str) or not reply.strip():
                raise ValueError("Empty model response")
            return ChatResponse(reply=reply.strip(), model=model)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail="The AI provider rejected the request.") from exc
    except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Could not get a response from the AI provider.") from exc
