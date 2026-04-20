# database.py
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

engine = create_engine("sqlite:///screen_watcher.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class ScreenEvent(Base):
    __tablename__ = "screen_events"
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    app_detected = Column(String, default="unknown")   # vscode, browser, etc
    context = Column(Text)                              # what AI saw on screen
    suggestion = Column(Text)                           # what AI suggested
    was_helpful = Column(Boolean, nullable=True)        # user feedback
    response_time_ms = Column(Float, default=0.0)
    screenshot_path = Column(String)                    # saved screenshot path


class AppSession(Base):
    __tablename__ = "app_sessions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    total_suggestions = Column(Integer, default=0)
    helpful_count = Column(Integer, default=0)


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()