import json

from .keys import WAITING_QUEUE, result_key


class JobQueue:
    def __init__(self, redis):
        self._redis = redis

    def is_completed(self, job_id):
        return self._redis.exists(result_key(job_id)) > 0

    def enqueue(self, job):
        self._redis.lpush(WAITING_QUEUE, json.dumps(job))
