import json

from .keys import WAITING_QUEUE


class Consumer:
    def __init__(self, redis, mailer, results):
        self._redis = redis
        self._mailer = mailer
        self._results = results

    def process_next(self):
        message = self._redis.lmove(WAITING_QUEUE, "job:active", "RIGHT", "LEFT")
        if message is None:
            return False
        job = json.loads(message)
        try:
            message_id = self._mailer.send(job["recipient"], job["template"])
            self._results.save(job["id"], {"status": "sent", "message_id": message_id})
        except Exception as exc:
            # One worker. Never automatically retry a possibly delivered email.
            print("processing_failed:", job["id"], exc)
            try:
                self._redis.lmove("job:active", "job:failed", "LEFT", "LEFT")
            except Exception as move_error:
                raise RuntimeError("Cannot move active job to failed") from move_error
        else:
            self._redis.lrem("job:active", 1, message)
        return True
