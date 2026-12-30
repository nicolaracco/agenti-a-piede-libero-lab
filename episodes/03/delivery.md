# Inspect the actual SMTP messages

On `main` or `03-verification`, run `make reset` once. This deletes all lab
data. Keep the results between cases so you can compare all five IDs.

## 1. Keep the key

    make send ID=kept
    make status

Repeat `make status` until you see one database row, one email and zero
waiting, active and failed jobs. Run `make retry ID=kept`. Expect
`already_completed` and no second email.

For each of the next three cases, wait for the first delivery to finish
before changing Redis. Check the cumulative counts below with `make status`.
After each retry, wait for the queues to empty before moving on.

## 2. Delete the key

Run `make send ID=deleted`. Wait for two rows and two emails.
Open `make redis-cli` and enter:

    DEL job:result:deleted
    QUIT

Expect DEL to return 1. Run `make retry ID=deleted`. Expect `queued`,
then two rows and three emails.

## 3. Replace the value

Run `make send ID=replaced`. Wait for three rows and four emails.
Open `make redis-cli` and enter:

    SET job:result:replaced x
    QUIT

Run `make retry ID=replaced`. Expect `already_completed` and four emails.

## 4. Let the key expire

Run `make send ID=expired`. Wait for four rows and five emails.
In `make redis-cli`, run `EXPIRE job:result:expired 1`. Expect 1.
Repeat `TTL job:result:expired` until it returns -2, then enter `QUIT`.
Run `make retry ID=expired`. Expect `queued`, then four rows and six emails.

## 5. Submit twice before processing

Repeat `make status` until you see four rows, six emails and zero waiting,
active and failed jobs. Only then stop the worker. Stopping it with an
active job can leave that job unfinished even after a restart. If that
happens, start over from `make reset`.

    make worker-stop
    make send ID=early
    make retry ID=early
    make status

Expect two waiting jobs and still six emails. Run `make worker-start`,
then repeat `make status` until the queues are empty and you see eight
emails and five rows.

## Compare the results

Group the messages in [MailDev](http://127.0.0.1:1080) by subject.
Open `make psql` and enter:

    SELECT job_id, count(*) FROM job_results GROUP BY job_id ORDER BY job_id;
    \q

| ID | Emails | Database rows |
| --- | ---: | ---: |
| kept | 1 | 1 |
| deleted | 2 | 1 |
| replaced | 1 | 1 |
| expired | 2 | 1 |
| early | 2 | 1 |

The producer checks existence before enqueueing. The worker sends before
saving, and PostgreSQL updates the existing row on conflict. A second
delivery can therefore leave one row. The inbox records SMTP acceptance
by MailDev only. No external recipients are involved.

For an automated repeat, run `make reset` then `make verify`.
