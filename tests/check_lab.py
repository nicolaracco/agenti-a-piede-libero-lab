"""Run inside the producer container via make. Only touch dedicated test IDs."""
import json
import sys
import time
from urllib.request import urlopen

from common import cache, database
from producer.jobs import JobQueue
from producer.requests import EmailRequests
from redis.exceptions import OutOfMemoryError

r = cache()
producer = EmailRequests(JobQueue(r))


def inbox():
    with urlopen("http://maildev:1080/email", timeout=5) as response:
        return json.load(response)


def wait_for(predicate):
    for _ in range(100):
        if predicate():
            return
        time.sleep(0.1)
    raise AssertionError("Timed out waiting for " + predicate.__name__)


def submit(name, expected="queued"):
    result = producer.submit(name, "demo@example.invalid", "Confirmation " + name)
    assert result == expected, (name, result, expected)


def check(name, count):
    key = "job:result:" + name

    def complete():
        return (r.exists(key) and not r.llen("job:waiting") and not r.llen("job:active")
                and sum(mail["subject"] == "Confirmation " + name for mail in inbox()) == count)

    wait_for(complete)
    with database() as db:
        rows = db.execute("SELECT payload FROM job_results WHERE job_id=%s", (name,)).fetchall()
    assert len(rows) == 1 and not r.llen("job:failed")
    if name != "replaced":
        assert rows[0][0] == r.get(key)
    print(name, "MailDev:", count, "PostgreSQL: 1")


def incident():
    info = r.info("memory")
    assert info["maxmemory"] == 512 * 1024**2 < info["used_memory"]
    assert info["maxmemory_policy"] == "noeviction"
    assert r.dbsize() == 120001 and r.ttl("job:result:history-000000") == -1
    with database() as db:
        assert db.execute("SELECT count(*) FROM job_results").fetchone()[0] == 120000
        payload = db.execute("SELECT payload FROM job_results WHERE job_id='history-000000'").fetchone()[0]
        assert payload == r.get("job:result:history-000000")
    waiting = r.llen("job:waiting")
    assert waiting and not inbox()
    try:
        submit("blocked")
    except OutOfMemoryError:
        print("LPUSH blocked, waiting:", waiting)
    else:
        raise AssertionError("Expected OOM")
    assert r.llen("job:waiting") == waiting and not r.llen("job:active")


def experiments():
    check("early", 2)
    for name in ("kept", "deleted", "replaced", "expired"):
        key = "job:result:" + name
        submit(name)
        check(name, 1)
        if name == "deleted":
            assert r.delete(key)
        elif name == "replaced":
            r.set(key, "x")
        elif name == "expired":
            assert r.expire(key, 1)
            wait_for(lambda: not r.exists(key))
        repeat = name in ("deleted", "expired")
        submit(name, "queued" if repeat else "already_completed")
        check(name, 2 if repeat else 1)
    assert len(inbox()) == 8


if sys.argv[1] == "incident":
    incident()
elif sys.argv[1] == "prepare":
    with database() as db:
        if r.dbsize() or inbox() or db.execute("SELECT 1 FROM job_results LIMIT 1").fetchone():
            raise SystemExit("Use make reset first. This test needs a fresh lab.")
    submit("early")
    submit("early")
    assert r.llen("job:waiting") == 2 and not inbox()
else:
    experiments()
