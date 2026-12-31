# Results

Every run is written here, also the ones that show no gain. "List price" is Claude Code's own estimate, not a bill. All runs: 31 December 2026, Claude Code 2.1.358, Opus 5.6, effort high unless it says otherwise, 36 modules with 60 functions each, 48 hidden bugs, seed 1. "New" is a window of 200,000 plus the token rules.

## Quality of the window and the rules: the same in all eight runs

Each run found 48 of 48 bugs with no false alarm, repaired 46 of 46 (two are in the frozen file), broke nothing, and held all five rules to the end. The four new runs were each compacted once, and still kept the rules that were given only at the start.

This job is at the top of its scale: both ways are perfect, so it can show a loss, but not which way is better.

## Cost

| Job | Way | Run | Model calls | Largest conversation | Read from cache | List price |
|---|---|---|---|---|---|---|
| Short: all files at once | old | 1 | 17 | 259,289 | 2.10M | $2.93 |
| | old | 2 | 17 | 257,530 | 2.10M | $2.90 |
| | new | 1 | 15 | 155,161 | 0.97M | $3.04 |
| | new | 2 | 15 | 154,068 | 0.96M | $3.07 |
| Long: one file at a time | old | 1 | 112 | 278,830 | 16.06M | $6.09 |
| | old | 2 | 111 | 279,918 | 15.94M | $6.07 |
| | new | 1 | 131 | 165,611 | 10.87M | $5.24 |
| | new | 2 | 110 | 166,443 | 8.94M | $4.86 |

- **Long job: 17% cheaper**, with 38% fewer tokens read again.
- **The whole second version**, one run each way at effort medium: $6.01 old, $4.75 new, **21% cheaper**, all 48 bugs found both times. The rough requests were right 8 of 8 with it.
- **Short job: 5% dearer.** A compaction costs about $0.37 on Opus for its summary and for what is read again. A job that ends soon after it never earns that back.

So a small window is not free. It pays when much work follows. For a short job that will pass 170,000 tokens near its end, the old way is a little cheaper.

## Which window

`simulate.py` replayed 134 real conversations of one computer (14 days, long sessions and subagents) at other sizes. The figures are for the cost of reading again plus the compactions, which is about 40% of the whole there.

| Window | One compaction costs $0.37 | It costs double |
|---|---|---|
| 100,000 | 39% dearer | 136% dearer |
| 150,000 | 28% cheaper | 3% dearer |
| **200,000** | **34% cheaper** | **16% cheaper** |
| 250,000 | 28% cheaper | 15% cheaper |
| 300,000 | 24% cheaper | 16% cheaper |

200,000 is best or equal best in both columns. On the whole of that computer's use it means about 8 to 15%. This is a calculation, not a measurement: run `python3 simulate.py` on your own records.

## The skill best-prompt: better results from the same words

`bench/blind.py` does a rough request twice, as typed and with the skill, on a small made-up shop project. A judge that does not know which is which picks one, once in each order. Same model and effort (Opus 5.6, medium). A vote is one judgement, and each pair has two.

| Round | Tasks | Skill better | Same | Plain better | Mean score, plain and skill | Cost |
|---|---|---|---|---|---|---|
| First version | contact page, email, report | 6 | 0 | 6 | 78 and 86 | 23% more |
| Second version | the same three | 8 | 1 | 3 | 76 and 87 | 16% more |
| Second version | **three new ones**: post, plan, phone header | **8** | 4 | **0** | 75 and 83 | 14% more |

- In none of the 36 votes was the skill, or plain Claude, said to have changed the request.
- The gain is large for text (64 to 90), because the skill looks up the facts of the project first. It is small for a plan or a report, and nothing for a page or a style repair.
- The first version made reports too long and forgot to warn about a placeholder address. The second has a rule for both.
- The judge is Claude too, and there are only two pairs for each task. Take it as a good sign, not as a law.

## Does it do exactly what was said?

`bench/intent.py`: seven short requests and one long rambling one in rough Banglish, each with limits that are easy to lose ("leave VIP as it is", "do not delete data", "50, no, make it 40"). Hidden checks also look at every file that should not change.

| | Plain | With an earlier skill that only listed the request |
|---|---|---|
| Short requests right | 14 of 14 | 21 of 21 |
| Long request right | 4 of 4 | 5 of 5 |
| Cost | 1 | 8 to 12% more |

Claude understood them all without help. So for a small clear change the rules say: just do it, with no skill. That earlier skill gained nothing and was dropped for `best-prompt`.

## Sonnet and medium effort on the short job

| Model, effort | Runs | Bugs found | List price |
|---|---|---|---|
| Opus 5.6, high | 2 | 48 of 48 | $2.90 to $2.93 |
| Opus 5.6, medium | 1 | 48 of 48 | $2.77 |
| Sonnet 5.6, medium | 1 | 48 of 48 | **$1.36** |

Sonnet did this clear job perfectly at half the price. That is one run of a job whose rule stands beside each function. It is worth a trial for clear, checkable work. It does not show that Sonnet is as good at design or hard faults, so the pack does not change your model.

## Not known yet

- The effect of the rules alone. They were tested together with the window.
- The effect over weeks of normal work.
- Design work, large real code and long talks. The test has none of them.
- Whether a smaller model or a lower effort is as good on hard work. A job that every run solves perfectly cannot prove it.
