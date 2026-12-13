from typing import Literal
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="ATHENA API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

class Preferences(BaseModel):
    identity: Literal['Male', 'Female', 'Neutral'] = 'Female'
    tone: Literal['Friendly', 'Professional', 'Strict', 'Sarcastic'] = 'Friendly'
    pace: Literal['Slow', 'Medium', 'Fast'] = 'Medium'
    voice: str = ''

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    preferences: Preferences = Field(default_factory=Preferences)

@app.get('/')
def home():
    return {'name': 'ATHENA', 'version': '0.1.0', 'status': 'online', 'ai_connected': False}

@app.get('/api/health')
def health():
    return {'status': 'online', 'ai_connected': False}

@app.post('/api/chat')
def chat(request: ChatRequest):
    return {'mode': 'diagnostic', 'reply': f'Backend received your message ({len(request.message)} characters). Preferences received: {request.preferences.identity}, {request.preferences.tone}, {request.preferences.pace}. The AI model is not connected yet.'}
