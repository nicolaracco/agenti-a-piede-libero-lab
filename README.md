# The Agenti a Piede Libero lab

The code used in the articles of [Agenti a Piede Libero](https://agentiapiedelibero.substack.com). You can open it, ask an agent the same question as the article and check the answer.

It is a teaching example with made-up data. A producer queues requests to send an email, a worker processes them. Redis, PostgreSQL and email delivery are simulated in the tests: there are no services to start and no email is ever sent.

## Episodes

| Episode | Question | Guide | Tags |
| --- | --- | --- | --- |
| 03 | Who uses the `job:result:*` keys? | [Open the exercise](episodes/03/README.md) | [`03-step-1`](https://github.com/nicolaracco/agenti-a-piede-libero-lab/tree/03-step-1), [`03-step-2`](https://github.com/nicolaracco/agenti-a-piede-libero-lab/tree/03-step-2), [`03-solution`](https://github.com/nicolaracco/agenti-a-piede-libero-lab/tree/03-solution) |

## How to move around

The history is linear, with one commit per step. Each step has a tag:

```sh
git clone https://github.com/nicolaracco/agenti-a-piede-libero-lab.git
cd agenti-a-piede-libero-lab
git switch --detach 03-step-1
```

To come back to the latest version, run `git switch main`. The steps contain only the code, without the guides: keep the guide open in your browser while you work.

## Requirements

- Git.
- A tool that can search and read code. The guides use Claude Code from the command line, tested with version 2.1.355, and need an account you are already signed in to. You can also follow the exercises by hand, with an editor.
- Python 3.9 or later, only if you want to run the tests. No packages to install.
- macOS or Linux for the commands in the guides.

## License

Code and guides are released under the [MIT license](LICENSE).
