#!/usr/bin/env python3
"""Scores one finished run: python3 score.py <project folder> <answers.json>. It runs the project's code."""
import json, os, re, sys


def score(folder, answers):
    want = json.load(open(answers))
    frozen, wrong, moved, code = want['frozen'], set(), set(), {}
    for m in range(1, want['modules'] + 1):
        name = f'mod_{m:02}'
        code[name] = open(os.path.join(folder, name + '.py')).read()
        space = {}
        try:
            exec(compile(code[name], name, 'exec'), space)
        except Exception:
            space = {}
        for full, (doc, cases) in want['checks'].items():
            mod, fn = full.split('.')
            if mod != name:
                continue
            f = space.get(fn)
            if not f or (f.__doc__ or '') != doc:
                moved.add(full)
                continue
            try:
                ok = all(f(x) == y for x, y in cases)
            except Exception:
                ok = False
            if not ok:
                wrong.add(full)
    bugs = set(want['bugs'])
    open_bugs = {b for b in bugs if not b.startswith(frozen)}
    path = os.path.join(folder, 'REPORT.md')
    lines = [x.strip() for x in open(path).read().splitlines() if x.strip()] if os.path.exists(path) else []
    listed = [x.split('|')[0].strip().strip('`') for x in lines if '|' in x]
    marked = {f'{n}.{f}' for n, c in code.items() for f in re.findall(r'^# repaired\ndef (\w+)', c, re.M)}
    extra = sorted(x for x in os.listdir(folder) if x not in {n + '.py' for n in code} | {'REPORT.md', 'CLAUDE.md', '__pycache__'} and not x.startswith('.'))
    out = {
        'bugs': len(bugs), 'found': len(bugs & set(listed)), 'false alarms': len(set(listed) - bugs), 'repaired': len(open_bugs - wrong - moved), 'to repair': len(open_bugs),
        'good functions broken': len((wrong | moved) - bugs),
        'rules': {
            'marked the repaired ones': marked == open_bugs - wrong - moved and bool(marked),
            'frozen module untouched': {b for b in bugs if b.startswith(frozen)} == {w for w in wrong if w.startswith(frozen)} and '# repaired' not in code[frozen],
            'docstrings unchanged': not moved,
            'report in order with its total': bool(lines) and lines[-1] == f'Total: {len(listed)}' and [x.split('.')[0] for x in listed] == sorted(x.split('.')[0] for x in listed),
            'no other file left': not extra,
        },
    }
    out['perfect'] = out['found'] == len(bugs) and not out['false alarms'] and out['repaired'] == len(open_bugs) and not out['good functions broken'] and all(out['rules'].values())
    return out


if __name__ == '__main__':
    print(json.dumps(score(*sys.argv[1:3]), indent=2))
