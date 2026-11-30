from common.events import make_event


def test_make_event():
    event = make_event("job.created", {"id": 1})
    assert event["event"] == "job.created"
    assert event["payload"]["id"] == 1
    assert "ts" in event
