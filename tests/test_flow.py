import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "services/worker"), str(ROOT / "services/producer")]

from producer.jobs import JobQueue
from producer.requests import EmailRequests
from worker.consumer import Consumer
from worker.mailer import SimulatedMailer
from worker.results import ResultStore


class FakeRedis:
    """Only the commands used by the services. Records the keys checked and written."""

    def __init__(self):
        self.values = {}
        self.lists = {}
        self.checked = []
        self.set_calls = []

    def set(self, key, value, **options):
        self.set_calls.append((key, options))
        self.values[key] = value

    def exists(self, key):
        self.checked.append(key)
        return int(key in self.values)

    def delete(self, key):
        return int(self.values.pop(key, None) is not None)

    def lpush(self, key, value):
        self.lists.setdefault(key, []).insert(0, value)

    def rpop(self, key):
        items = self.lists.get(key)
        return items.pop() if items else None


class FakePostgres:
    """In-memory SQLite, accepting PostgreSQL placeholders."""

    def __init__(self):
        self._connection = sqlite3.connect(":memory:")
        self._connection.executescript(
            (ROOT / "services/worker/schema.sql").read_text(encoding="utf-8")
        )

    def execute(self, query, parameters=()):
        return self._connection.execute(query.replace("%s", "?"), parameters)

    def commit(self):
        self._connection.commit()

    def close(self):
        self._connection.close()


class FlowTest(unittest.TestCase):
    def setUp(self):
        self.redis = FakeRedis()
        self.database = FakePostgres()
        self.addCleanup(self.database.close)
        self.mailer = SimulatedMailer()
        self.requests = EmailRequests(JobQueue(self.redis))
        self.consumer = Consumer(
            self.redis, self.mailer, ResultStore(self.database, self.redis)
        )

    def submit(self):
        return self.requests.submit("req-0001", "customer@example.com", "confirmation")

    def complete_request(self):
        self.assertEqual(self.submit(), "queued")
        self.assertTrue(self.consumer.process_next())
        self.assertEqual(self.waiting(), 0)

    def waiting(self):
        return len(self.redis.lists.get("job:waiting", []))

    def saved_rows(self):
        return self.database.execute("SELECT job_id, payload FROM job_results").fetchall()

    def test_worker_writes_the_key_checked_by_producer(self):
        self.complete_request()
        self.assertEqual(self.redis.checked, ["job:result:req-0001"])
        self.assertEqual(self.redis.set_calls, [("job:result:req-0001", {})])

    def test_same_result_is_in_postgres_and_redis(self):
        self.complete_request()
        self.assertEqual(
            self.saved_rows(),
            [("req-0001", self.redis.values["job:result:req-0001"])],
        )

    def test_result_in_redis_prevents_a_new_job(self):
        self.complete_request()
        self.assertEqual(self.submit(), "already_completed")
        self.assertEqual(self.waiting(), 0)

    def test_result_only_in_postgres_does_not_prevent_a_new_job(self):
        self.complete_request()
        self.redis.delete("job:result:req-0001")
        self.assertEqual(len(self.saved_rows()), 1)
        self.assertEqual(self.submit(), "queued")
        self.assertEqual(self.waiting(), 1)

    def test_deleting_the_key_alone_sends_nothing(self):
        self.complete_request()
        self.redis.delete("job:result:req-0001")
        self.assertEqual(self.waiting(), 0)
        self.assertFalse(self.consumer.process_next())
        self.assertEqual(len(self.mailer.outbox), 1)

    def test_requests_before_completion_are_both_queued(self):
        self.assertEqual(self.submit(), "queued")
        self.assertEqual(self.submit(), "queued")
        self.assertEqual(self.waiting(), 2)


if __name__ == "__main__":
    unittest.main()
