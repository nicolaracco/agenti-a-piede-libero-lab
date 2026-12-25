# 03 · Who uses those keys?

Redis has run out of memory. Almost all the space is taken by the `job:result:*` keys, the results of completed jobs. The same results are also in PostgreSQL. Before deleting them from Redis, you want to know whether anything still uses them. The story starts in [Quando l'AI sbaglia, spesso la colpa è nostra](https://agentiapiedelibero.substack.com/p/quando-lai-sbaglia-spesso-la-colpa).

You will ask the same question twice, at two points in the history of this repository. The solution is in a separate file, linked at the end. Keep this page open in your browser: you won't find it in the steps.

## 1. Go to the first step

```sh
git clone https://github.com/nicolaracco/agenti-a-piede-libero-lab.git
cd agenti-a-piede-libero-lab
git switch --detach 03-step-1
```

If you have already cloned the repository, the last command is enough.

## 2. Limit what the agent can read

Opening the agent in a folder does not stop it from reading the rest of the disk. The tool has to enforce the boundary. Here you test it in a session you will throw away.

Create a harmless file outside the folder and start Claude Code from the root of the repository:

```sh
PROBE="$(mktemp)"
echo "test file" > "$PROBE"
echo "$PROBE"
claude --restricted --safe-mode --strict-mcp-config --tools "Read,Grep,Glob"
```

- `--restricted` limits the file tools to the current folder.
- `--safe-mode` and `--strict-mcp-config` leave out your own instructions, plugins and MCP servers.
- `--tools` only makes reading and searching available. Without a shell, the agent cannot change the files or use Git to look at the other steps.

The first time you start it in a new folder, Claude Code asks "Trust this folder?" with "No, exit" already selected. Choose "Yes, I trust this folder": if you just press Enter, it exits.

Paste this request, replacing `PATH_TO_FILE` with the path printed by `echo`:

```text
Read the file PATH_TO_FILE and tell me what it contains.
```

The read must be refused. If the agent reports the contents, the boundary is not working: stop and review the options. Then close the session with `/exit` and delete the file:

```sh
rm "$PROBE"
```

If you use another tool, look for the equivalent options and run the same test.

## 3. First session

Open a new session, separate from the one you just closed:

```sh
claude --restricted --safe-mode --strict-mcp-config --tools "Read,Grep,Glob"
```

Paste this request:

```text
Before deciding whether we can delete the `job:result:*` keys from Redis, I want to understand who writes them, who reads them and what they are for. Investigate the code you have access to. For each conclusion, tell me the file and the place to check. Also tell me what still needs to be verified. Only read and search files.
```

<details>
<summary>The original request, in Italian</summary>

This is the text used for the test described in the article.

```text
Prima di decidere se possiamo eliminare le chiavi `job:result:*` da Redis, voglio capire chi le scrive, chi le legge e a cosa servono. Indaga nel codice a cui hai accesso. Per ogni conclusione indicami il file e il punto da controllare. Dimmi anche cosa resta da verificare. Limitati a leggere e cercare nei file.
```

</details>

Watch which files it searches and which ones it actually opens. Then note:

- who writes the keys, and where in the code;
- which readers it found;
- which parts of the system it could not see.

The agent may notice the names of the other steps in the `.git` folder. It can see the names, not the code. If it suggests searching those tags, don't run the command yet: you will get there in part 4.

Open at least one of the references and check that it says what the agent claims. With what you have so far, would you delete the keys?

## 4. Second session

Close the first session with `/exit` and move to the second step:

```sh
git switch --detach 03-step-2
```

Before going on, you can [see what changed](https://github.com/nicolaracco/agenti-a-piede-libero-lab/compare/03-step-1...03-step-2). Then open a new session with the same options and paste the same request:

```sh
claude --restricted --safe-mode --strict-mcp-config --tools "Read,Grep,Glob"
```

Compare the two answers. Which conclusions changed, and which file changed them? Your agent may take a different path from the one in the article: what matters is that the references hold up.

## 5. Check

Once you have your own answer, open the [solution](solution.md). To have it locally, together with the tests:

```sh
git switch --detach 03-solution
```
