# The pipeline

The same circle for every change. A saving counts only when the quality test passes.

```
measure -> choose one change -> test old against new -> keep or undo -> install -> measure again
```

1. **Measure.** `python3 audit.py --days 14`. Write down where the tokens go.
2. **Choose one change** for the largest part. One at a time, or you cannot tell which one worked.
3. **Test.** `python3 bench/run.py old out/old-1` and `python3 bench/run.py new out/new-1`, two of each or more. Do it again with `--steps` for a long job of many steps: a change can help one and hurt the other. For the window, `python3 simulate.py` first shows, without a single token, which sizes are worth a test. Two equal runs also differ, so one pair proves nothing.
4. **Keep or undo.** Quality first: bugs found, bugs repaired, nothing good broken, every rule of the task held to the end. One loss against the old way is a fail, whatever it saves.
5. **Install** with `python3 install.py --apply`. It makes a backup.
6. **Measure again** after two weeks of normal work. Compare the weight for a finished job, not the weight for a day: people do more when it costs less.

## A working day

| Moment | Do |
|---|---|
| New job | New session or `/clear`. Set model and effort now, not in the middle |
| During | Let Claude batch its calls. `/context` shows what fills the conversation |
| Before a long break | `/compact`, or write the state file and `/clear`: the cache is gone after an hour (5 minutes with an API key) |
| Job done | State to a file, commit, `/clear` |
| Many independent parts | Subagents, each with exact files and a short return. Else one agent |

## The tests

| Test | Question |
|---|---|
| `bench/run.py` | Does a long job stay correct, and what does it cost? |
| `bench/intent.py` | Is exactly what was said done, no less and no more? |
| `bench/blind.py` | Is the result better, judged without knowing which is which? |

## What the bug test does

`bench/make.py` writes a project whose bugs have known places: each docstring is the rule, and some code breaks it. Claude must read all of it, repair the bugs, leave one frozen file alone, and write a report in a fixed form. `bench/score.py` runs every function and checks every rule.

The rules are given only at the start, so the test also shows whether a compaction loses the user's words.

What it does not show: design work, large real code, or many hours of talk. Use your own work for that.
