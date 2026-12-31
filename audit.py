#!/usr/bin/env python3
"""Where do the tokens go? Reads Claude Code's own records on this computer. Sends nothing anywhere.

    python3 audit.py [--days 14] [--json]

It prints shares and counts only: no text, no project names. Weights are Anthropic's list
prices. On a subscription this is a measure of weight, not a bill.
"""
import argparse, collections, glob, json, os, time

# dollars per million tokens: input, cache read. A 5 minute write is 1.25 x input, a 1 hour
# write 2 x, output 5 x. https://platform.claude.com/docs/en/about-claude/pricing (31 December 2026)
PRICES = {
    'claude-fable-5-2': (8, .2), 'claude-fable-5-1': (10, .25), 'claude-fable-5': (10, 1),
    'claude-opus-5-6': (4, .2), 'claude-opus-5-5': (4, .2), 'claude-opus-5': (5, .5), 'claude-opus-4-': (5, .5),
    'claude-sonnet-5-6': (2, .1), 'claude-sonnet-5-5': (2, .1), 'claude-sonnet-5': (2, .2), 'claude-sonnet-4-': (3, .3),
    'claude-haiku-5-5': (.1, .01), 'claude-haiku-4-5': (1, .1),
}


def price(model):
    for name in sorted(PRICES, key=len, reverse=True):
        if (model or '').startswith(name):
            return PRICES[name]
    return None


def cost(model, u):
    """The cost of one call, by part; None for a model with no known price."""
    p = price(model)
    if not p:
        return None
    base, read = p
    w = u.get('cache_creation_input_tokens') or 0
    w1 = (u.get('cache_creation') or {}).get('ephemeral_1h_input_tokens') or 0
    r, new, out = u.get('cache_read_input_tokens') or 0, u.get('input_tokens') or 0, u.get('output_tokens') or 0
    if model.startswith('claude-haiku-5-5') and w + r + new > 100000:
        base, read = .5, .05
    return {'read again': r * read / 1e6, 'cache write': ((w - w1) * 1.25 + w1 * 2) * base / 1e6,
            'new input': new * base / 1e6, 'output': out * base * 5 / 1e6}


def calls(path):
    """Each model call of one record once: a call is written down once per part of its answer."""
    last = {}
    with open(path, errors='ignore') as f:
        for line in f:
            if '"usage"' not in line:
                continue
            try:
                e = json.loads(line)
            except ValueError:
                continue
            m = e.get('message') or {}
            if e.get('type') == 'assistant' and m.get('usage') and m.get('id'):
                last[m['id']] = m  # the last copy has the full output count
    return last


def measure(files):
    parts, models, kinds, sessions = (collections.Counter() for _ in range(4))
    size, starts, seen, unknown = [], [], set(), 0
    over = {100000: 0, 150000: 0, 200000: 0}
    for path in files:
        sub = '/subagents/' in path.replace(os.sep, '/')
        whose = path.replace(os.sep, '/').split('/subagents/')[0].removesuffix('.jsonl')
        first = True
        for i, m in calls(path).items():
            if i in seen:
                continue
            seen.add(i)
            u, c = m['usage'], cost(m.get('model'), m['usage'])
            if c is None:
                unknown += 1
                continue
            t = sum(c.values())
            parts.update(c)
            models[m['model']] += t
            kinds['subagents' if sub else 'main sessions'] += t
            sessions[whose] += t
            r = u.get('cache_read_input_tokens') or 0
            full = r + (u.get('cache_creation_input_tokens') or 0) + (u.get('input_tokens') or 0)
            size.append(full)
            if first:
                starts.append(full)
                first = False
            for cap in over:
                over[cap] += max(0, r - cap) * price(m['model'])[1] / 1e6
    total = sum(parts.values())
    if not total:
        return None
    share = lambda c: {k: round(100 * v / total, 1) for k, v in c.most_common()}
    mid = lambda a: sorted(a)[len(a) // 2]
    return {
        'calls': len(size), 'weight in dollars': round(total, 2), 'where, %': share(parts), 'models, %': share(models), 'who, %': share(kinds),
        'heaviest two sessions, %': round(100 * sum(v for _, v in sessions.most_common(2)) / total, 1),
        'usual conversation size': mid(size), 'usual size at the start': mid(starts), 'calls above 200k, %': round(100 * sum(x > 200000 for x in size) / len(size), 1),
        'most that a smaller window can save, %': {str(k): round(100 * v / total, 1) for k, v in over.items()}, 'calls with no known price': unknown,
    }


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--days', type=float, default=14)
    a.add_argument('--json', action='store_true')
    a = a.parse_args()
    root = os.path.join(os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude'), 'projects')
    since = time.time() - a.days * 86400
    m = measure(f for f in glob.glob(root + '/**/*.jsonl', recursive=True) if os.path.getmtime(f) > since)
    if not m:
        raise SystemExit(f'No records of the last {a.days:g} days in {root}')
    if a.json:
        print(json.dumps(m, indent=2))
    else:
        for k, v in m.items():
            print(f'{k}: ' + (', '.join(f'{x} {y}' for x, y in v.items()) if isinstance(v, dict) else f'{v:,}'))
