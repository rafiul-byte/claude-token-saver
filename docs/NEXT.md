# What is left to try

State on 31 December 2026. The pack works and is measured ([RESULTS.md](RESULTS.md)). This page keeps the research that has not been turned into a rule yet, so that the work can go on from here.

Rule for all of it: **quality first**. Nothing goes into the pack until a side by side test shows the same quality.

## 1. A cheaper model for helper agents (the largest open chance)

Helper agents were 43% of the cost on the computer where this was made, and Opus helpers alone about 36%. Sonnet 5.6 costs half as much for each token.

| What is known | Source |
|---|---|
| Sonnet 5.6 found 48 of 48 bugs for less than half the price. One run, a clear job | [RESULTS.md](RESULTS.md) |
| Opus 5.5 with Sonnet 5.5 helpers at medium effort matched Opus alone, for about a third less | [Anthropic](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) |
| Haiku helpers: 32% less, but 4 points worse | the same page |
| No such numbers were found for the 5.6 models | searched 31 December 2026 |

**Does Sonnet give the same quality? Not known for hard work.** Until it is measured:

| Work | Model |
|---|---|
| Plan, design, hard faults, the last check | Opus |
| Finding files, running tests, making lists, work with clear rules | may be tried on Sonnet, with Opus checking |

The test to make: hard tasks where a mistake is easy (a fault across several files, a change with a hidden limit, a review with planted faults and traps). Both models, the same tasks, at least three runs each, hidden checks. Where Sonnet is worse, that kind of work stays on Opus.

## 2. Effort

Anthropic's numbers for Opus 5.5 on SWE-bench Pro (the page of section 1):

| Effort | Solved | Cost for a task |
|---|---|---|
| low | 87.4% | $0.11 |
| medium | 92.8% | $0.21 |
| high | 95.3% | $0.29 |
| xhigh | 96.7% | $0.74 |
| low, and the failed ones again at high | about 97% | $0.17 |

The last row is the interesting one: cheap first, dear only where a check fails. It works only where a check can tell that it failed. Changing the effort in the middle of a conversation breaks the cache, so the second try should be a new helper.

## 3. Papers with a gain that is not tested here

| Paper | They report | Why it is not in the pack |
|---|---|---|
| [AgentDiet](https://arxiv.org/abs/2509.23586) | 21 to 36% cheaper, same performance | Removes parts of the conversation while it runs. Claude Code has no setting for it |
| [EET](https://arxiv.org/abs/2601.05777) | 32% cheaper on average, at most 0.2% worse | Stops hopeless tries early. Could become a rule: "after three failed tries, stop and say so" |
| [Agent Capsules](https://arxiv.org/abs/2605.00410) | Asking for shorter output hurts when it is already short | A reason to leave answers alone |
| [FlowPlan](https://arxiv.org/abs/2611.13241) | Fewer tokens with a map of the code, quality from 4.6 points worse to 4.5 better | No clear result |

## 4. Closed roads

- Shorter answers: under 1% of the cost.
- Shorter requests: about 16,000 tokens in 14 days, nothing.
- Dropping old tool output step by step: dearer, because the cache breaks.
- A window of 100,000: dearer than 200,000.
- A hook that cuts test output: only 9% of command output.
