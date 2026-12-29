import json
from urllib.request import urlopen

from common import cache, database

r = cache()
memory = r.info("memory")
print("Redis:", memory["used_memory_human"], "/", memory["maxmemory_human"],
      memory["maxmemory_policy"], "keys:", r.dbsize())
for queue in ("waiting", "active", "failed"):
    print(queue, r.llen("job:" + queue))
with database() as db:
    print("PostgreSQL rows:", db.execute("SELECT COUNT(*) FROM job_results").fetchone()[0])
with urlopen("http://maildev:1080/email", timeout=10) as response:
    print("MailDev messages:", len(json.load(response)))
