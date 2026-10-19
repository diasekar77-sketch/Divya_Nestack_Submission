from datetime import datetime
import json
import uuid
from database import AttemptModel, EventModel, SessionLocal, init_db
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, HttpUrl



app = FastAPI(title="Nestack Webhook Delivery Engine")


class EventCreateRequest(BaseModel):
  type: str
  payload: dict
  webhook_url: str


def serialize_attempt(attempt):
  return {
      "attempted_at": attempt.attempted_at.isoformat(),
      "http_status": attempt.http_status,
      "outcome": attempt.outcome,
  }


def serialize_event(event, include_attempts=False):
  data = {
      "id": event.id,
      "type": event.type,
      "payload": json.loads(event.payload),
      "webhook_url": event.webhook_url,
      "status": event.status,
      "created_at": event.created_at.isoformat(),
  }
  if include_attempts:
    data["attempts"] = [serialize_attempt(a) for a in event.attempts]
  return data


@app.post("/events", status_code=status.HTTP_201_CREATED)
def ingest_event(payload_data: EventCreateRequest):
 
  db = SessionLocal()
  try:
    event_id = str(uuid.uuid4())
    new_event = EventModel(
        id=event_id,
        type=payload_data.type,
        payload=json.dumps(payload_data.payload),
        webhook_url=str(payload_data.webhook_url),
        status="pending",
        next_retry_at=datetime.utcnow(), 
    )
    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return {
        "id": new_event.id,
        "type": new_event.type,
        "payload": json.loads(new_event.payload),
        "webhook_url": new_event.webhook_url,
        "status": new_event.status,
        "created_at": new_event.created_at.isoformat(),
    }
  finally:
    db.close()


@app.get("/events")
def list_events():
 
  db = SessionLocal()
  try:
    events = db.query(EventModel).all()
    return [serialize_event(e, include_attempts=True) for e in events]
  finally:
    db.close()


@app.get("/events/{event_id}")
def get_event(event_id: str):
 
  db = SessionLocal()
  try:
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    if not event:
      raise HTTPException(status_code=404, detail="Event not found")
    return serialize_event(event, include_attempts=True)
  finally:
    db.close()


@app.post("/events/{event_id}/retry")
def manual_retry(event_id: str):
 
  db = SessionLocal()
  try:
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    if not event:
      raise HTTPException(status_code=404, detail="Event not found")

   
    if event.status != "dead":
      raise HTTPException(
          status_code=400,
          detail=(
              "Event is not dead. Manual retry is only permitted for dead"
              " events."
          ),
      )

    
    event.status = "pending"
    event.next_retry_at = datetime.utcnow()
    db.query(AttemptModel).filter(AttemptModel.event_id == event.id).delete()
    db.commit()

    return {"message": "Event re-queued successfully", "id": event.id}
  finally:
    db.close()