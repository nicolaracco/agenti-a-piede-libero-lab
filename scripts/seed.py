"""Load synthetic history without sending mail. Run with the worker stopped."""
import json

from common import cache, database
from worker.keys import WAITING_QUEUE, result_key

COUNT = 120_000
MIB = 1024**2


def seed(db, r):
    if r.dbsize() or db.execute("SELECT 1 FROM job_results LIMIT 1").fetchone():
        raise SystemExit("Expected an empty lab. Use make reset first.")
    # Import the snapshot with headroom, then restore the incident limit.
    r.config_set("maxmemory", "640mb")
    try:
        with db.cursor().copy("COPY job_results (job_id, payload) FROM STDIN") as copy:
            pipe = r.pipeline(transaction=False)
            for i in range(COUNT):
                key = f"history-{i:06}"
                value = json.dumps(dict(status="sent", message_id=key, trace="x"*3930))
                copy.write_row((key, value))
                pipe.set(result_key(key), value)
                if (i + 1) % 500 == 0:
                    pipe.execute()
        db.commit()
        print("History:", COUNT, "results.", r.info("memory")["used_memory_human"])
        # Account for allocator differences with a variable backlog of pending jobs.
        for batch in range(600):
            if r.info("memory")["used_memory"] >= 513*MIB and batch:
                break
            jobs = [json.dumps(dict(id=f"pending-{batch}-{i}", recipient="demo@example.invalid",
                                    template="confirmation", context="y"*3900)) for i in range(64)]
            r.lpush(WAITING_QUEUE, *jobs)
        else:
            raise RuntimeError("Unexpected memory use; reset the lab.")
    finally:
        r.config_set("maxmemory", "512mb")
    print("Waiting:", r.llen(WAITING_QUEUE), "Memory:", r.info("memory")["used_memory_human"])


if __name__ == "__main__":
    with database() as db:
        seed(db, cache())
