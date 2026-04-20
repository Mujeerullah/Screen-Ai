# main.py
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db, ScreenEvent
import screen_watcher
from vision_engine import chat_with_ai

app = FastAPI(title="Screen AI")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class ChatRequest(BaseModel):
    message: str
    event_id: int


@app.get("/events")
def get_events(limit: int = 20, db: Session = Depends(get_db)):
    events = db.query(ScreenEvent).order_by(ScreenEvent.id.desc()).limit(limit).all()
    return [{
        "id": e.id,
        "time": str(e.timestamp),
        "app": e.app_detected,
        "task": e.context,
        "suggestion": e.suggestion,
        "helpful": e.was_helpful,
        "ms": e.response_time_ms
    } for e in events]


@app.post("/chat")
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    event = db.query(ScreenEvent).filter_by(id=req.event_id).first()
    context = f"App: {event.app_detected}\nTask: {event.context}\nIssue: {event.suggestion}" if event else ""
    reply = chat_with_ai(req.message, context)
    return {"reply": reply}


@app.post("/feedback/{event_id}/{helpful}")
def feedback(event_id: int, helpful: bool, db: Session = Depends(get_db)):
    e = db.query(ScreenEvent).filter_by(id=event_id).first()
    if e:
        e.was_helpful = helpful
        db.commit()
    return {"ok": True}


@app.post("/pause")
def pause():
    screen_watcher.is_paused = True
    return {"status": "paused"}


@app.post("/resume")
def resume():
    screen_watcher.is_paused = False
    return {"status": "watching"}


@app.get("/status")
def status():
    return {"paused": screen_watcher.is_paused}