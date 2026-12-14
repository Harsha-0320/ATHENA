from chat_stream import ChatStream, stream_reply
from contextlib import asynccontextmanager
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime
import re
from local_voice import router as voice_router
from speech import router as speech_router
import accounts
import cloud_tutor
import weather
import study
import practice
import learner
import coaching
from typing import Annotated
from fastapi import Header
from brain import asks_local_date, Busy, TooLong, conversation, load_provider


@asynccontextmanager
async def lifespan(app):
    app.state.provider = None
    app.state.failed = False
    try:
        app.state.provider = load_provider()
    except Exception as exc:
        app.state.failed = True
        print("Local model unavailable:", type(exc).__name__)
    yield
    app.state.provider = None


app = FastAPI(title="ATHENA API", version="0.7.0", lifespan=lifespan)
app.include_router(voice_router)
app.include_router(speech_router)
app.include_router(accounts.router)
app.include_router(study.router)
app.include_router(practice.router)
app.include_router(learner.router)
app.add_middleware(CORSMiddleware, allow_credentials=True, expose_headers=["X-Athena-Fallback"], allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["GET", "POST"], allow_headers=["Content-Type","Authorization"])


class Preferences(BaseModel):
    identity: Literal['Male', 'Female', 'Neutral'] = 'Female'
    tone: Literal['Friendly', 'Professional', 'Strict', 'Sarcastic'] = 'Friendly'
    pace: Literal['Slow', 'Medium', 'Fast'] = 'Medium'
    voice: str = Field(default='', max_length=1024)


class Profile(BaseModel):
    preferences: Preferences
    memory: str = Field(default="", max_length=500)


@app.post("/api/account/profile")
def profile(body: Profile, auth: accounts.Auth):
    return accounts.save_profile(auth, body.preferences, body.memory)


class Turn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=12000)
    answer: str = Field(min_length=1, max_length=12000)


class ChatRequest(BaseModel):
    provider: Literal["local", "cloud", "auto"] = "local"
    model_config = ConfigDict(extra="forbid")
    message: str = Field(min_length=1, max_length=12000, pattern=r"\S")
    preferences: Preferences = Field(default_factory=Preferences)
    language: Literal["en","hi","mr"] = "en"
    learning_note: str = Field(default='', max_length=500)
    continuation: str = Field(default='', max_length=12000)
    stream: bool = False
    history: list[Turn] = Field(default_factory=list, max_length=6)


@app.get('/')
def home():
    return {'name': 'ATHENA', 'version': app.version, **health()}


@app.get('/api/health')
def health():
    return {'status': 'online', 'ai_connected': app.state.provider is not None,
            'mode': 'unavailable' if app.state.failed else 'ai' if app.state.provider else 'diagnostic'}


@app.post('/api/chat')
def chat(request: ChatRequest, authorization: Annotated[str | None, Header()] = None):
    if request.language == "en" and not request.continuation:
        forecast = weather.answer(request.message)
        if forecast:
            return forecast
    query = " ".join(request.message.lower().split()).strip(" ?!.")
    if re.fullmatch(
        r"(?:(?:hey )?athena,? )?(?:please )?(?:(?:what(?: is|'?s)?|(?:can you )?tell me) )?"
        r"(?:the )?(?:current |local )?(time|date and time|time and date)(?: is it)?(?: right now| now)?",
        query
    ):
        now = datetime.now()
        stamp = now.strftime("%A, %d %B %Y at %I:%M %p" if "date" in query else "%I:%M %p")
        return {"mode": "clock", "reply": f"Local time is {stamp}."}
    today = date.today()
    if asks_local_date(request.message):
        return {"mode":"clock", "reply": f"Today is {today:%A, %d %B %Y}."}
    if request.provider != "local" and (request.language != "en" or request.continuation):
        raise HTTPException(422, "Choose Local for this request.")
    fallback = False
    lesson = None
    if authorization and request.language == "en" and not request.continuation and request.provider != "cloud":
        lesson = coaching.for_account(authorization, request.message)
    if not lesson and cloud_tutor.route(request.provider, request.message, bool(request.history)) == "cloud":
        try:
            answer = cloud_tutor.generate(request.message, request.preferences.tone)
            return {"mode": "ai", "source": "Cloud", "reply": answer}
        except cloud_tutor.CloudUnavailable:
            fallback = True
            if request.provider == "cloud":
                raise HTTPException(503, "Cloud unavailable. Try again or select Local.") from None
    if app.state.failed:
        raise HTTPException(503, "Local model unavailable. Check the model file and restart FastAPI.")
    if app.state.provider is None:
        return {'mode': 'diagnostic', 'reply': f'Diagnostic only. Received {len(request.message)} characters. Preferences received: {request.preferences.identity}, {request.preferences.tone}, {request.preferences.pace}.'}

    provider = app.state.provider
    if request.language in ("hi", "mr"):
        from translation import english_request, TranslatedProvider
        provider = TranslatedProvider(provider, request.language)
        try:
            request = english_request(request)
        except Exception:
            raise HTTPException(503, "Translation unavailable. Check the local translation model.") from None
    messages = conversation(request, today)
    if lesson:
        messages[-1]["content"] += "\n\n" + coaching.instruction(lesson)
    if request.continuation:
        messages.append({"role": "assistant", "content": request.continuation})
    if request.stream and hasattr(provider, "stream"):
        response = ChatStream(stream_reply(provider, messages, lesson=lesson))
        if fallback:
            response.headers["X-Athena-Fallback"] = "local"
        return response
    try:
        reply = provider.generate(messages)
        if not reply:
            raise ValueError
    except Busy:
        raise HTTPException(429, "ATHENA is busy. Try again shortly.")
    except TooLong:
        raise HTTPException(413, "Please shorten your message to fit the local model.")
    except Exception:
        raise HTTPException(502, "Generation failed. Please retry.") from None
    return {"mode": "ai", "reply": reply, **({"lesson":lesson} if lesson else {}), **({"fallback": True} if fallback else {})}
