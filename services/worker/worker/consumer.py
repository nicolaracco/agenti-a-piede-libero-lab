import json

from .keys import WAITING_QUEUE


class Consumer:
    def __init__(self, redis, mailer, results):
        self._redis = redis
        self._mailer = mailer
        self._results = results

    def process_next(self):
        message = self._redis.rpop(WAITING_QUEUE)
        if message is None:
            return False

        job = json.loads(message)
        message_id = self._mailer.send(job["recipient"], job["template"])
        self._results.save(job["id"], {"status": "sent", "message_id": message_id})
        return True
