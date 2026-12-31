---
name: token-audit
description: Measure where this computer's Claude Code tokens go and name the largest waste. Use when the user types /token-audit or asks why tokens, usage or the plan limit run out fast.
---

# Token audit

1. Run `python3 <this skill's folder>/audit.py --days 14`. It reads local records and prints only shares and counts.
2. Say the largest part first, in plain words, with its number.
3. Match it to one fix, and give at most two:

| What is large | Fix |
|---|---|
| read again, and usual size above 150,000 | one job in one session, `/clear` between jobs, a smaller window |
| cache write | fewer long breaks inside a session, no model or effort change in the middle, smaller tool output |
| output | lower effort only for work that a test checks |
| subagents | fewer, for independent parts only, each with exact files |
| heaviest two sessions above 30% | split such work into several sessions with a state file |

4. Never advise a cheaper model or a lower effort without a side by side test on the user's own work.
