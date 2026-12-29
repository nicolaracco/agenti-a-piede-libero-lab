# 02 · Why did delivery stop?

Follow the [startup commands](../../README.md#start-here) through make logs.
The producer source is intentionally absent at this step. Its container
runs the lab utilities. Ask the agent to investigate only the checked-out
files and the lab containers. Start with the worker log.

    make redis-cli

Inside Redis, try these read-only commands:

    INFO memory
    CONFIG GET maxmemory
    CONFIG GET maxmemory-policy
    INFO keyspace
    SCAN 0 COUNT 10
    MEMORY USAGE job:result:history-000000
    TTL job:result:history-000000
    LLEN job:waiting
    LLEN job:active
    LLEN job:failed
    QUIT

Compare the sampled key with PostgreSQL via `make psql`:

    SELECT count(*) FROM job_results;
    SELECT job_id, length(payload) FROM job_results LIMIT 3;
    \q

Redis starts with a 512 MiB limit and noeviction. The limit stays fixed.
With the worker stopped, the seed loads 120,000 synthetic results into
Redis and PostgreSQL without sending historical mail. It then queues
batches of 512 requests until Redis refuses a batch.

The seed builds each batch inside Redis using Lua and adds it with one
LPUSH. This keeps the client input buffer small. Redis can accept a batch
that takes memory over the limit and reject the next write. The number of
waiting jobs depends on the allocator. The worker starts after the seed
exits. Redis creates the active and failed lists only when populated.

If the first log is empty, repeat `make logs` after two seconds.
Check that waiting stays positive, the inbox stays empty and the worker
logs claim_failed. What can you conclude from the worker alone?
Keep the data and [continue with the producer](../03/README.md).
