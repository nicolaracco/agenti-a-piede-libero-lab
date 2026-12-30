# Agenti a Piede Libero · Email delivery lab

A customer is waiting for email. The worker reports a Redis memory error.
Recreate the incident, inspect the services and test a coding agent’s advice.

Use Git, Docker with Compose v2 supporting `--wait`, and GNU Make on macOS
or Linux. Allow 3 GiB of Docker memory and 4 GiB of free disk space.
No Python installation or API key is needed for the Compose exercises.

## Start here

```sh
git clone https://github.com/nicolaracco/agenti-a-piede-libero-lab.git
cd agenti-a-piede-libero-lab
git switch --detach 02-incident
make up
make seed
make status
make logs
```

[02 · Diagnose the incident](episodes/02/README.md) → [03 · Investigate and test](episodes/03/README.md).
Keep the guides open in your browser. The first two tags omit the answers.
Use one checkout at a time. All tags share the Compose project apl-redis-lab.
Run `make up` after switching tags to rebuild the Python services.

## Try a single email instead

From main or 03-investigation, on an empty lab:

```sh
make up
make send ID=order-123
make status
# Wait for the worker to finish before retrying.
make retry ID=order-123
```

Open [MailDev](http://127.0.0.1:1080). The worker sends SMTP to a local
inbox with no outbound relay. Only the web UI is published on loopback.
If the port is occupied, run `export MAILDEV_PORT=1081` before startup.
Use synthetic data only. The producer runs on demand via Compose exec.

| Command | Effect |
| --- | --- |
| make up | Build and start the services |
| make seed | Stop the worker, fill an empty Redis at its fixed 512 MiB limit and restart the worker |
| make worker-stop / make worker-start | Stop or restart the worker. Wait for empty queues and no active job before stopping it. |
| make status / make logs | Inspect memory, queues, rows and inbox / show recent worker logs |
| make redis-cli / make psql | Open a shell inside the lab |
| make verify-incident | Check the seeded state on 03-verification or main |
| make verify | Exercise five scenarios on an empty lab on 03-verification or main |
| make reset | Delete the lab data and start fresh |
| make down | Remove the lab containers, network and data |

Redis and MailDev are ephemeral. If containers restart or an import fails,
use `make reset` before starting over. Never point these scripts at live data.
This is a single-worker teaching example. It has no recovery for interrupted
active jobs and no guarantee of exactly-once delivery.

[MIT license](LICENSE)
