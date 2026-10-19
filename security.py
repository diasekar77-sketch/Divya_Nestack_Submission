import hashlib
import hmac


WEBHOOK_SECRET = "nestack_secure_webhook_secret_2026"


def generate_hmac_signature(payload_body: str) -> str:
 
  return hmac.new(
      WEBHOOK_SECRET.encode("utf-8"),
      payload_body.encode("utf-8"),
      hashlib.sha256,
  ).hexdigest()