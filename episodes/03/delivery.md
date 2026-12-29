# Inspect the actual SMTP messages

On main or 03-verification, use a fresh lab. Reset deletes all lab data.

    make reset
    make send ID=demo
    make status

Wait for one row, one email and empty queues. Run `make retry ID=demo`.
Expect already_completed. Now use `make redis-cli` and enter:

    DEL job:result:demo
    QUIT

Retry the same ID again and wait for completion. Compare the two messages
in MailDev with the single row in PostgreSQL via `make psql`:

    SELECT * FROM job_results WHERE job_id='demo';

Repeat with a fresh ID for each experiment. Instead of DEL, try
`SET job:result:other x` for ID other, or `EXPIRE job:result:late 1`
for ID late and wait until TTL returns -2. For the early case, run
`make worker-stop`, send and retry ID early, check for two waiting jobs,
then run `make worker-start`.

| Case | MailDev messages | Final rows per ID |
| --- | ---: | ---: |
| Completed, key kept | 1 | 1 |
| Completed, key deleted | 2 | 1 |
| Completed, value replaced with x | 1 | 1 |
| Completed, key expired | 2 | 1 |
| Both submissions before processing | 2 | 1 |

The producer checks existence before enqueueing. The worker sends before
saving, and PostgreSQL updates the existing row on conflict. A second
delivery can therefore leave one row. The inbox records SMTP acceptance
by MailDev only. No external recipients are involved.

For an automated repeat, run `make reset` then `make verify`.
