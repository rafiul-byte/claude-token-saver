# claude-token-saver

Fewer tokens and better prompts in Claude Code, with the same model, the same effort and quality tests that can say no.

> **Measured:** a long job cost 17 to 21% less, with every bug still found. A short job cost 5% more. All runs are in [docs/RESULTS.md](docs/RESULTS.md).

## Install on any computer

Needs Claude Code and Python 3.9 or later. Nothing else.

```bash
git clone https://github.com/rafiul-byte/claude-token-saver
cd claude-token-saver
python3 install.py            # shows what would change
python3 install.py --apply    # makes a backup, then changes it
```

It works in every project, because it goes into `~/.claude`. Start a new session afterwards. Take it out with `python3 install.py --remove`.

## What it changes

| Part | What it does |
|---|---|
| `autoCompactWindow` in `settings.json` | A long conversation is made short at 200,000 tokens. Choose another number with `--window` |
| A marked block in `CLAUDE.md` | [The token rules](rules/TOKEN-RULES.md): batch calls, search first, one job per session, what a summary must keep |
| The skill `/token-audit` | Shows where your tokens go |
| The skill `/best-prompt` | Say it short and rough, in any language. It keeps your words, adds what a good result needs from the project, and does the job. Judged blind on three new tasks: better 8 times, the same 4 times, worse never |

It does not touch your model, your effort, or any other setting.

## See where your tokens go

```bash
python3 audit.py --days 14
```

It reads Claude Code's records on your own computer, prints shares and counts, and sends nothing. `python3 simulate.py` then shows which window would have been cheapest for your own sessions.

## Read more

- [docs/METHODS.md](docs/METHODS.md): what engineers at Anthropic, JetBrains, Manus and Cognition do, with sources and their numbers
- [docs/PIPELINE.md](docs/PIPELINE.md): the steps, and how the quality test works
- [docs/RESULTS.md](docs/RESULTS.md): every test run, the bad ones too
- [docs/NEXT.md](docs/NEXT.md): research not turned into a rule yet, and the roads that are closed

MIT license.
