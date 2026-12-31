# What the engineers do

Each method with its source, the number the source gives, and what this pack does with it. "None" means that the source gives no measured number. Read on 31 December 2026.

## Why a long conversation costs so much

A model remembers nothing between two calls, so Claude Code sends the whole conversation again on every step. The prompt cache makes that cheap, but not free. On Opus and Sonnet 5.6 a token read from the cache costs 5% of a new one; writing it costs 125% (kept 5 minutes) or 200% (kept 1 hour) ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)). A hundred steps with 200,000 tokens in view read 20 million tokens.

So there are four levers: a smaller conversation, fewer steps, less written to the cache, and less output.

## The methods

| Method | Who | Their number | In this pack |
|---|---|---|---|
| **Compaction**: near the limit, replace the conversation by a summary that keeps the decisions | [Anthropic, context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | None | Setting `autoCompactWindow`, and rules for what a summary must keep |
| **Drop old tool output** and keep the reasoning | [JetBrains Research, The Complexity Trap](https://arxiv.org/abs/2508.21433) | About half the cost at the same solve rate, on SWE-agent, not on Claude Code | The compact rules drop what can be read again |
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

## Warnings from people who measured

- [claude-code-token-optimization](https://github.com/makinggainz/claude-code-token-optimization): most of its savings could not be proven later, and saved tokens were spent on more work.
- [A measured look at 1,674 sessions](https://www.avanderlee.com/ai-development/reduce-token-usage-claude-code-codex-cursor/): 94% of the tokens were cache reads, and under 1% were the agent's replies.
- [The Spark](https://thespark.fr/en/journal/reducing-coding-agent-token-usage): a smaller model that read files for the main one missed a subtle bug.

## Tried on paper and left out

**A hook that cuts long command output.** On the computer where this pack was made, test output was 9% of all command output, at about 1,100 tokens a call, and repeated or very long lines were under 5%. A cut could hide a line that matters, for almost no gain. Measure your own first.
