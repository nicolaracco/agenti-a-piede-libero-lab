"""Load synthetic history and queue requests with the worker stopped."""
import json

from redis.exceptions import OutOfMemoryError

from common import cache, database
from worker.keys import WAITING_QUEUE, result_key

COUNT = 120_000
LIMIT = 512 * 1024**2

# Build one batch inside Redis so incoming client buffers do not fill memory
# before the jobs reach the queue. Each batch is a single LPUSH.
QUEUE_BATCH = """
local jobs = {}
for i = 1, 512 do
    jobs[i] = cjson.encode({
        id = 'pending-' .. ARGV[1] .. '-' .. i,
        recipient = 'demo@example.invalid',
        template = 'confirmation',
        context = string.rep('y', 3900)
    })
end
return redis.call('LPUSH', KEYS[1], unpack(jobs))
"""


def seed(db, r):
    info = r.info("memory")
    if info["maxmemory"] != LIMIT or info["maxmemory_policy"] != "noeviction":
        raise SystemExit("Expected 512 MiB and noeviction. Check docker-compose.yml.")
    if r.dbsize() or db.execute("SELECT 1 FROM job_results LIMIT 1").fetchone():
        raise SystemExit("Expected an empty lab. Use make reset first.")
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
    for batch in range(100):
        try:
            r.eval(QUEUE_BATCH, 1, WAITING_QUEUE, batch)
        except OutOfMemoryError:
            print("Redis rejected the next batch (OOM).")
            break
    else:
        raise RuntimeError("Redis did not fill up. Check the lab configuration.")
    r.close()
    info = r.info("memory")
    if info["used_memory"] <= LIMIT or not r.llen(WAITING_QUEUE):
        raise RuntimeError("No sustained memory pressure after loading the queue.")
    print("Waiting:", r.llen(WAITING_QUEUE), "Memory:", info["used_memory_human"])


if __name__ == "__main__":
    with database() as db:
        seed(db, cache())
