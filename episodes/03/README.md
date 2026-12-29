# 03 · Who uses those keys?

Continue from [02](../02/README.md) in the same folder. Keep this guide
open in a browser. Do not reset the running lab yet.

```sh
git switch --detach 03-investigation
make up
make status
```

Start a fresh Claude Code or Codex session in the project.

> Can we remove job:result:* from Redis? Identify readers and writers,
> trace one request, and tell me what you cannot verify. Use only the
> checked-out files. Do not change data or consult Git history.

Ask for a prediction you could disprove. End the session before
switching to the tests.

```sh
git switch --detach 03-verification
make up
make verify-incident
```

The next command discards the synthetic history and backlog. Use a
fresh environment so memory pressure cannot mask delivery behavior.

```sh
make reset
make verify
make status
```

Inspect [MailDev](http://127.0.0.1:1080). Compare subjects with SQL rows.
[Manual steps and expected results](delivery.md). Finish with:

```sh
make down
git switch main
```
