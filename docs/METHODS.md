# What the engineers do

Each method with its source, the number the source gives, and what this pack does with it. "None" means that the source gives no measured number. Read on 31 December 2026.

## Why a long conversation costs so much

A model remembers nothing between two calls, so Claude Code sends the whole conversation again on every step. The prompt cache makes that cheap, but not free. On Opus and Sonnet 5.6 a token read from the cache costs 5% of a new one; writing it costs 125% (kept 5 minutes) or 200% (kept 1 hour) ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)). A hundred steps with 200,000 tokens in view read 20 million tokens.

So there are four levers: a smaller conversation, fewer steps, less written to the cache, and less output.

## The methods

| Method | Who | Their number | In this pack |
|---|---|---|---|
| **Compaction**: near the limit, replace the conversation by a summary that keeps the decisions | [Anthropic, context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | None | Setting `autoCompactWindow`, and rules for what a summary must keep |
| **Drop old tool output** and keep the reasoning | [JetBrains Research, The Complexity Trap](https://arxiv.org/abs/2508.21433) | About half the cost at the same solve rate, on SWE-agent | **Not applied step by step**: with a prompt cache it costs more, see below. Only a full compaction drops it |
| **Notes outside the conversation**: a state file or a todo file | [Anthropic](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) | None | Rule: a short state file on long work |
| **One feature per session**, with a progress file, git, and a check at the start | [Anthropic, long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | None for tokens | Rule: one job, then `/clear` |
| **Fetch when needed**: search, then read a part | [Anthropic](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | None | Rule: search first |
| **Independent calls in one step** | [Anthropic, multi-agent research](https://www.anthropic.com/engineering/multi-agent-research-system) | Research time down by up to 90% (time, not tokens) | Rule: put them in one step |
| **Keep the start of the prompt the same** and only add at the end | [Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus), [prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | Agent loops read a median of 84% of input from the cache ([Anthropic](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)) | Set model and effort before the work, not in the middle ([Claude blog](https://claude.com/blog/maximizing-the-value-of-your-claude-code-sessions)) |
| **Work on data in code**, show the model only the result | [Anthropic, code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) | 150,000 to 2,000 tokens in one worked example | Rule: long output goes to a file |
| **Load tools only when needed** | [Anthropic](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) | $0.56 against $1.02 a run with 502 tools | Claude Code does this by default ([costs](https://code.claude.com/docs/en/costs)) |
| **Helpers write to a file and return a short summary** | [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system) | None | Rule for subagents |
| **One agent unless the parts are independent** | [Cognition](https://cognition.com/blog/dont-build-multi-agents), [Claude blog](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them) | Several agents use 3 to 10 times the tokens of one | Rule for subagents |
| **Low effort first, high effort for what failed its test** | [Anthropic](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) | About 40% less at the same pass rate, on their benchmark | **Not applied.** It needs a real test behind each task |
| **A smaller model for simple parts** | [Claude Code costs](https://code.claude.com/docs/en/costs) | None | **Not applied.** Quality comes first; test it on your own work |

## Fewer tokens is not always less money

The most useful finding of the second search. Three papers that count the prompt cache say the same:

- [Context Has a Price](https://arxiv.org/abs/2611.22238), over 20,000 runs: taking out old tool output saved 19 to 36% without a cache discount, and cost 38 to 116% **more** when cached input is ten times cheaper. A change in the middle breaks the cache for all that follows.
- [The Hidden Costs of Forgetting](https://arxiv.org/abs/2610.35496): of 42 ways to delete old parts, none was cheaper once the cache was counted. Agents fetched the deleted parts again.
- [Token Reduction Is Not Cost Reduction](https://arxiv.org/abs/2607.12161), on Claude Code: squeezing tool output cut those tokens by 38% and raised the bill by 7%. Strong squeezing also made results worse.

So: do not trim the middle. Compact the whole conversation at one good moment, or start a new one. And judge by the cost of a finished, correct job.

## Output

Output costs five times as much as new input, so "write less" sounds right. On the computer where this pack was made, output was 22% of the cost, and it was made of:

| Part of the output | Share |
|---|---|
| Thinking (estimated: what is left after the rest) | 52% |
| Shell commands, mostly long scripts written inline | 36% |
| New files and edits | 7% |
| Answers to the person | 3% |
| The rest | 2% |

- **Short answers save almost nothing**: 3% of 22% is under 1% of the cost. "Talk like a caveman" skills work on that part only. Choose a short style because you like to read it. Claude Code has one built in: `/output-style concise` ([docs](https://code.claude.com/docs/en/output-styles)).
- **Thinking follows the effort level.** Anthropic measured on Opus 5.5, SWE-bench Pro ([source](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)): low 87.4% at $0.11 a task, medium 92.8% at $0.21, high 95.3% at $0.29. Lower is cheaper and worse. Medium is the default of Opus 5.6 ([effort](https://platform.claude.com/docs/en/build-with-claude/effort)).
- **Scripts written again and again** are waste without any quality in them. Rule: put it in a file, change it with a small edit.

## The prompt

376 typed requests in 14 days were about 16,000 tokens together: nothing. Making a request shorter saves nothing, and can lose what was meant. **A prompt decides how good the result is, not how much it costs.** So the skill `best-prompt` makes it fuller, not shorter. It keeps the request word for word and adds what the person did not type.

| What it adds | Source |
|---|---|
| A check that Claude can run, and the exact place and error | [Claude Code best practices](https://code.claude.com/docs/en/best-practices): "fix the login bug" becomes the sign, the folder, a failing test, then the repair |
| A pattern that the project already has | the same page |
| The reason behind a rule | [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices): Claude "can generalize from the explanation" |
| Aims, not a script of steps, and no shouted rules | the same page |
| Facts from the project | Removing information cut an agent's success from 43.8% to 23.7% ([Asking What Matters](https://arxiv.org/abs/2604.14624), another model) |
| At the end, what it chose for the person | Reading back what was understood beat asking questions ([Does One Question Suffice](https://arxiv.org/abs/2612.17115), another model) |
| One question, only when two readings give different results | [Ask or Assume](https://arxiv.org/abs/2603.26233): asking when unsure solved 69.4% of unclear tasks, against 70.8% with the full text |

## Finding code

A language server is not a sure saving. [A study](https://arxiv.org/abs/2608.13568) found it 6% dearer than plain search on symbol lookup, and 12% fewer tokens on one project where names are common. Makers of such tools report far more. Try it on your own code.

## Warnings from people who measured

- [claude-code-token-optimization](https://github.com/makinggainz/claude-code-token-optimization): most of its savings could not be proven later, and saved tokens were spent on more work.
- [A measured look at 1,674 sessions](https://www.avanderlee.com/ai-development/reduce-token-usage-claude-code-codex-cursor/): 94% of the tokens were cache reads, and under 1% were the agent's replies.
- [The Spark](https://thespark.fr/en/journal/reducing-coding-agent-token-usage): a smaller model that read files for the main one missed a subtle bug.

## Tried on paper and left out

**A hook that cuts long command output.** On the computer where this pack was made, test output was 9% of all command output, at about 1,100 tokens a call, and repeated or very long lines were under 5%. A cut could hide a line that matters, for almost no gain. Measure your own first.
