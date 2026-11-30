from datetime import datetime, timezone


def make_event(name: str, payload: dict) -> dict:
    return {"event": name, "payload": payload, "ts": datetime.now(timezone.utc).isoformat()}
