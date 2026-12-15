import logging

import redis
from redis.exceptions import RedisError

from application.api.config import settings
from application.api.metrics import (
    CACHE_HITS,
    CACHE_MISSES,
    CACHE_ERRORS
)


logger = logging.getLogger("opsguardian")

redis_client = redis.Redis.from_url(
    settings.redis_url,
    decode_responses=True,
    socket_connect_timeout=1,
    socket_timeout=1,
    health_check_interval=30
)


def check_redis():
    return redis_client.ping()


def get_cache(key):
    try:
        value = redis_client.get(key)

        if value is None:
            CACHE_MISSES.inc()
        else:
            CACHE_HITS.inc()

        return value

    except RedisError:
        CACHE_ERRORS.labels(operation="get").inc()

        logger.warning(
            "Redis unavailable; falling back to database"
        )

        return None


def set_cache(key, value, ttl=60):
    try:
        return redis_client.setex(key, ttl, value)

    except RedisError:
        CACHE_ERRORS.labels(operation="set").inc()

        logger.warning("Unable to populate Redis cache")

        return False


def delete_cache(key):
    try:
        return redis_client.delete(key)

    except RedisError:
        CACHE_ERRORS.labels(operation="delete").inc()

        logger.warning("Unable to delete Redis cache entry")

        return False
