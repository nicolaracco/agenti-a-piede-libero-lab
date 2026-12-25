import json

from .keys import result_key

INSERT_RESULT = """
INSERT INTO job_results (job_id, payload)
VALUES (%s, %s)
ON CONFLICT (job_id) DO UPDATE SET payload = excluded.payload
"""


class ResultStore:
    def __init__(self, database, redis):
        self._database = database
        self._redis = redis

    def save(self, job_id, result):
        payload = json.dumps(result)
        self._database.execute(INSERT_RESULT, (job_id, payload))
        self._database.commit()
        self._redis.set(result_key(job_id), payload)
