# Agenti a Piede Libero · 03

Continue in the same directory with the data from `02-incident`.
Keep the existing queue and results. Do not run `make seed` or `make reset`.

    make up
    make status
    make logs

Redis still has a fixed 512 MiB limit. Check that requests are waiting
and the worker reports `claim_failed: OOM`. The local inbox at
http://127.0.0.1:1080 should be empty.

The producer source is now available. Start a fresh Claude Code or Codex
session in this directory and follow the investigation in the guide
you opened before switching tags. End the session before switching to
`03-verification`. Keep the lab running for the incident check.
