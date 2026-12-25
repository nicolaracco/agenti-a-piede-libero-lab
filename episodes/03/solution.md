# 03 · Solution

This page contains the solution. If you haven't tried yet, go back to the [exercise](README.md).

## First step: worker only

1. [`Consumer.process_next`](../../services/worker/worker/consumer.py#L12) takes a job from the queue, simulates sending the email and calls `ResultStore.save`.
2. [`ResultStore.save`](../../services/worker/worker/results.py#L17) writes the result to PostgreSQL and then to Redis, with `set` and no expiry.
3. The key comes from [`result_key`](../../services/worker/worker/keys.py#L4) and has the form `job:result:<id>`.

Nothing in these files reads the key. The only thing the worker reads from Redis is the `job:waiting` queue.

**You can conclude** that the worker writes the keys and does not read them back.

**You cannot conclude** that nothing uses them. Other services may read the same Redis, and you can't see them here.

## Second step: worker and producer

1. [`EmailRequests.submit`](../../services/producer/producer/requests.py#L5) receives a request with its identifier and calls `JobQueue.is_completed`.
2. [`JobQueue.is_completed`](../../services/producer/producer/jobs.py#L10) uses `exists` to check whether the key is in Redis.
3. The key comes from the producer's own [`result_key`](../../services/producer/producer/keys.py#L4). It is a different function from the worker's, but it builds the same string. The request identifier becomes the job `id`, the same one the worker uses to save the result.
4. If the key exists, `submit` returns `already_completed`. Otherwise it queues the job.

| Same request, already completed | Outcome |
| --- | --- |
| Result present in Redis | No new job |
| Result missing from Redis, present in PostgreSQL | One new job in the queue |

The producer never looks at PostgreSQL. The copy in the database preserves the result, but does not prevent the request from being queued again.

## How far this conclusion goes

- Deleting the key does not send anything. The same request has to be submitted again: at that point a new job is queued and, when the worker processes it, the email is sent a second time.
- The check does not cover concurrent requests. Two identical requests that arrive before the worker has finished are both queued, even if nothing is deleted.
- The code does not show the configuration. Whether the two services use the same Redis instance remains to be verified.
- The code does not say whether, or how often, a request is submitted again, nor whether there are other readers outside these two services.

## Try it with the tests

From the root of the repository, on `03-solution` or `main`:

```sh
python3 -B -m unittest discover -s tests -v
```

The `-B` option stops Python from leaving cache folders behind, which would stay there when you go back to an earlier step.

The cases are in [`tests/test_flow.py`](../../tests/test_flow.py). They use a simulated Redis, and SQLite in place of PostgreSQL: they verify the logic of the example, not the behaviour of the real services.
