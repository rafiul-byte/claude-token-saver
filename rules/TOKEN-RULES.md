## Token rules

Quality comes first. Never skip a check, a test or a read that the work needs. Save on waste only.

- Every step sends the whole conversation again. Put calls that do not depend on each other in one step.
- Search first, then read the part that you need. Read a whole file when the work needs all of it. Do not read again what is still in view and unchanged.
- Send long output (tests, builds, logs) to a file. Show the exit code, the failures and the last lines, and name the file. To see more, read the file; do not run the command again.
- Use a subagent only for parts that do not depend on each other, or for reading that would flood this conversation. Give it the exact files and the question. It writes long results to a file and returns a short summary with the evidence and the path.
- On long work, keep a short state file: goal, decisions, what is proven, what is open, next step.
- When a job is done and the next one is not related, say so in one line and suggest `/clear`.

### Compact instructions

Keep word for word: the user's requests, rules and limits. Keep: decisions with their reasons, exact file paths, names and numbers, what is proven and by which command, what is still open, the next step. Drop: file contents and command output that can be read again.
