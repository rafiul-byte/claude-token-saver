#!/usr/bin/env python3
"""Which window would have been cheapest for your own past sessions? Reads local records only.

    python3 simulate.py [--days 14] [--overhead 0.37]

It replays how each conversation grew, and compacts it at other sizes. A compaction is charged
the overhead (dollars on Opus, scaled for other models) for its summary and for reading again
what was dropped. The default is what bench/run.py measured. Try double: if a window still
wins, the answer is safe. It cannot see quality.
"""
import argparse, glob, os, time
from audit import calls, price

# a fresh start, a summary with what is kept, and how far below the window a compaction begins
FRESH, SUMMARY, MARGIN = 40000, 10000, 30000


def full(u):
    return sum(u.get(k) or 0 for k in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens'))


def replay(steps, window, overhead):
    """steps: (size, model) of each call in order. Gives the cost of reading and compacting."""
    size = before = steps[0][0]
    after = min(size, FRESH) + SUMMARY  # a resumed conversation starts large, but is not large after a compaction
    cost, n = 0.0, 0
    for now, model in steps:
        base_price, read = price(model)
        if now < before * .6:  # it was really compacted here
            if size > now:
                size, cost, n = now, cost + overhead * base_price / 4, n + 1
        else:
            size = max(0, size + now - before)
        before = now
        if window and size > max(window - MARGIN, after):
            size, cost, n = after, cost + overhead * base_price / 4, n + 1
        cost += size * read / 1e6
    return cost, n


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--days', type=float, default=14); a.add_argument('--overhead', type=float, default=.37)
    a = a.parse_args()
    root = os.path.join(os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude'), 'projects')
    since, runs, seen = time.time() - a.days * 86400, [], set()
    for f in sorted(glob.glob(root + '/**/*.jsonl', recursive=True)):
        if os.path.getmtime(f) < since:
            continue
        steps = [(full(m['usage']), m['model']) for i, m in calls(f).items() if i not in seen and not seen.add(i) and price(m.get('model'))]
        if len(steps) > 1:
            runs.append(steps)
    if not runs:
        raise SystemExit('No records found')
    for over in (a.overhead, a.overhead * 2):
        real = [replay(s, None, over) for s in runs]
        today = sum(c for c, _ in real)
        print(f'{len(runs)} conversations, one compaction costs ${over:.2f}. As they really ran: ${today:.0f} at list price, {sum(n for _, n in real)} compactions')
        for w in (100000, 150000, 200000, 250000, 300000, 400000):
            r = [replay(s, w, over) for s in runs]
            c = sum(x for x, _ in r)
            print(f'  window {w:>7,}: ${c:.0f}, {100 * (today - c) / today:+.0f}% saved of this part, {sum(n for _, n in r)} compactions')
