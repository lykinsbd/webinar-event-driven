import hmac
import hashlib
import base64
from fastapi import FastAPI, Request, HTTPException
import uvicorn

app = FastAPI()
SHARED_KEY = "supersecretkey"


def verify_signature(payload, received_signature):
    data = f"{payload}".encode()
    expected_signature = base64.b64encode(
        hmac.new(SHARED_KEY.encode(), data, hashlib.sha256).digest()
    ).decode("utf-8")
    print(f"\nExpected Signature: v1,{expected_signature}")
    print(f"Received Signature: {received_signature}\n")
    return hmac.compare_digest(f"v1,{expected_signature}", received_signature)


@app.get("/")
async def health_check():
    return {"status": "success", "message": "Webhook server is running"}


@app.post("/webhooks")
async def catch_all(request: Request):
    headers = request.headers
    message_id = headers.get("webhook-id")
    timestamp = headers.get("webhook-timestamp")
    received_signature = headers.get("webhook-signature")
    payload = await request.json()

    # Validate required headers and payload
    if not all([message_id, timestamp, received_signature, payload]):
        raise HTTPException(
            status_code=400, detail="Missing required headers or payload"
        )
    
    print(f"\nHeaders: {request.headers}")
    print(f"Payload: {payload}\n")

    # Verify the signature
    if not verify_signature(payload, received_signature):
        raise HTTPException(status_code=403, detail="Invalid webhook signature")

    return {"status": "success", "message": "Webhook received and verified"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5001, log_level="info")