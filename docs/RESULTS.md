# Results

Every run is written here, also the ones that show no gain. "List price" is Claude Code's own estimate, not a bill. All runs: 31 December 2026, Claude Code 2.1.358, Opus 5.6, effort high, 36 modules with 60 functions each, 48 hidden bugs, seed 1. "New" is a window of 200,000 plus the token rules.

## Quality: the same in all eight runs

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

## Not known yet

- The effect of the rules alone. They were tested together with the window.
- The effect over weeks of normal work.
- Design work, large real code and long talks. The test has none of them.
- Lower effort and smaller models. A job that every run solves perfectly cannot prove that they are as good, so they are not in the pack.
