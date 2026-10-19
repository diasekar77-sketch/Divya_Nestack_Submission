from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker


SQLALCHEMY_DATABASE_URL = "sqlite:///./webhooks.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class EventModel(Base):
  __tablename__ = "events"

  id = Column(String, primary_key=True, index=True)
  type = Column(String, nullable=False)
  payload = Column(Text, nullable=False)  # Stored as a JSON string
  webhook_url = Column(String, nullable=False)
  status = Column(
      String, default="pending"
  )  
  next_retry_at = Column(
      DateTime, nullable=True
  )  
  created_at = Column(DateTime, default=datetime.utcnow)

  attempts = relationship(
      "AttemptModel", back_populates="event", cascade="all, delete-orphan"
  )


class AttemptModel(Base):
  __tablename__ = "attempts"

  id = Column(Integer, primary_key=True, index=True)
  event_id = Column(String, ForeignKey("events.id"), nullable=False)
  attempted_at = Column(DateTime, default=datetime.utcnow)
  http_status = Column(Integer, nullable=True)  # Null if timeout/network error
  outcome = Column(String, nullable=False)  # "success" or "failed"

  event = relationship("EventModel", back_populates="attempts")


def init_db():
  Base.metadata.create_all(bind=engine)