from datetime import datetime, timedelta
import time
import requests
from database import AttemptModel, EventModel, SessionLocal
from security import generate_hmac_signature


RETRY_INTERVALS = [
    timedelta(seconds=30),
    timedelta(minutes=5),
    timedelta(minutes=30),
]


def process_event_delivery(event_id: str):
  db = SessionLocal()
  try:
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    if not event or event.status in ["delivered", "dead"]:
      return

    headers = {
        "Content-Type": "application/json",
        "X-Webhook-Signature": generate_hmac_signature(event.payload),
    }

    http_status = None
    outcome = "failed"
    is_success = False

    try:
      
      response = requests.post(
          event.webhook_url, data=event.payload, headers=headers, timeout=10
      )
      http_status = response.status_code
      if 200 <= response.status_code < 300:
        is_success = True
        outcome = "success"
    except (requests.exceptions.Timeout, requests.exceptions.RequestException):
      http_status = None
      outcome = "failed"

    
    attempt = AttemptModel(
        event_id=event.id,
        attempted_at=datetime.utcnow(),
        http_status=http_status,
        outcome=outcome,
    )
    db.add(attempt)
    db.commit()
    db.refresh(event)

    total_attempts = len(event.attempts)

    if is_success:
      event.status = "delivered"
      event.next_retry_at = None
    else:
      
      if total_attempts > len(RETRY_INTERVALS):
        event.status = "dead"
        event.next_retry_at = None
      else:
        event.status = "failed"
       
        interval = RETRY_INTERVALS[total_attempts - 1]
        event.next_retry_at = datetime.utcnow() + interval

    db.commit()
  except Exception as e:
    print(f"Error processing delivery for event {event_id}: {e}")
  finally:
    db.close()


def run_background_worker():
  print("-> Background webhook delivery engine started...")
  while True:
    db = SessionLocal()
    try:
      now = datetime.utcnow()
      
      events_to_run = (
          db.query(EventModel)
          .filter(
              (EventModel.status == "pending")
              | (
                  (EventModel.status == "failed")
                  & (EventModel.next_retry_at <= now)
              )
          )
          .all()
      )

      for event in events_to_run:
        process_event_delivery(event.id)

    except Exception as e:
      print(f"Worker loop error: {e}")
    finally:
      db.close()

    time.sleep(2) 

if __name__ == "__main__":
  run_background_worker()