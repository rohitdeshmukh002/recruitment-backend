import json
import logging

from common.config import settings

logger = logging.getLogger(__name__)


async def publish(topic: str, event: dict) -> None:
    try:
        from aiokafka import AIOKafkaProducer

        producer = AIOKafkaProducer(bootstrap_servers=settings.kafka_bootstrap)
        await producer.start()
        try:
            await producer.send_and_wait(topic, json.dumps(event).encode())
        finally:
            await producer.stop()
    except Exception as exc:
        logger.warning("Kafka skipped (%s): %s", topic, exc)
