"""Optional user-configured webhook notifications; no credentials are stored in this repo."""
from __future__ import annotations
import json
import os
from urllib.request import Request, urlopen

def send_alert_webhook(events: list[dict], webhook_url: str | None = None) -> dict:
    url = webhook_url or os.environ.get("ALTMASH_NOTIFY_URL")
    if not events:
        return {"sent": False, "reason": "no_alert_events"}
    if not url:
        return {"sent": False, "reason": "ALTMASH_NOTIFY_URL_not_configured"}
    if not url.startswith("https://"):
        raise ValueError("Notification webhook must use HTTPS")
    message = "\n".join(
        f'{item["symbol"]}: {item["condition"]} {item["level"]}; latest bar close {item["price"]}'
        for item in events
    )
    payload = json.dumps({"topic": "ALTMASH stock alerts", "message": message,
                          "title": "ALTMASH US stock alert"}).encode("utf-8")
    request = Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=10) as response:
        status = int(response.status)
    return {"sent": 200 <= status < 300, "http_status": status, "event_count": len(events)}
