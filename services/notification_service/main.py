from fastapi import Depends, FastAPI
from pydantic import BaseModel
from redis import Redis

from common.config import settings
from common.security import require_auth

app = FastAPI(title="notification-service")


class NotificationIn(BaseModel):
    message: str


def get_redis() -> Redis:
    return Redis.from_url(settings.redis_url, decode_responses=True)


@app.get("/health")
def health():
    return {"status": "ok", "service": "notification"}


@app.get("/")
def list_notifications(_: str = Depends(require_auth)):
    return get_redis().lrange("notifications", 0, 49)


@app.post("/")
def push_notification(body: NotificationIn, _: str = Depends(require_auth)):
    r = get_redis()
    r.lpush("notifications", body.message)
    r.ltrim("notifications", 0, 99)
    return {"ok": True, "message": body.message}
