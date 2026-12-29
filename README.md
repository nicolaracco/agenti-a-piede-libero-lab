# Agenti a Piede Libero · 03

Docker Compose v2 with --wait, Git and GNU Make on macOS/Linux. Allow 3 GiB
of Docker memory and 4 GiB of free disk space. Run from this directory:

    make up
    make seed
    make status
    make logs
    make redis-cli
    make psql

The worker cannot deliver queued email. Investigate the logs and the two
databases. Use make send ID=order-123 and make retry ID=order-123 to submit requests after make reset.
Open http://127.0.0.1:1080 for the local inbox. Only synthetic data is used.
The seed imports a snapshot with temporary headroom, then restores 512 MiB
before starting the worker. Use an empty lab. Do not mix with other labs.
Use make reset for a fresh environment or make down to remove it.
Both discard all data in this Compose project.
