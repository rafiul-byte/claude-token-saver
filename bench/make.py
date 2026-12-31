#!/usr/bin/env python3
"""Makes a project with bugs whose places are known, so that a run of Claude can be scored.

    python3 make.py <project folder> <answers.json> [--modules 24] [--functions 60] [--seed 1]
"""
import argparse, json, os, random

T = {  # what the docstring promises, the right body, and wrong bodies that look right
    'fee': ('Add {p} percent to the amount. The added part is never below {lo} and never above {hi}.',
            'part = amount * {p} / 100\n    part = max({lo}, min({hi}, part))\n    return round(amount + part, 2)',
            ['part = amount * {q} / 100\n    part = max({lo}, min({hi}, part))\n    return round(amount + part, 2)',
             'part = amount * {p} / 100\n    part = max({lo}, part)\n    return round(amount + part, 2)',
             'part = amount * {p} / 100\n    part = max({lo}, min({hi}, part))\n    return round(part, 2)']),
    'tier': ('Give {x} for an amount up to and including {a}, {y} above that up to and including {b}, and {z} above {b}.',
             'if amount <= {a}:\n        return {x}\n    if amount <= {b}:\n        return {y}\n    return {z}',
             ['if amount < {a}:\n        return {x}\n    if amount <= {b}:\n        return {y}\n    return {z}',
              'if amount <= {a}:\n        return {x}\n    if amount < {b}:\n        return {y}\n    return {z}',
              'if amount <= {a}:\n        return {y}\n    if amount <= {b}:\n        return {x}\n    return {z}']),
    'late': ('The first {g} days are free. After them each day costs {r}, and the cost stops at {c}.',
             'days = max(0, amount - {g})\n    return min({c}, days * {r})',
             ['days = max(0, amount - {g} + 1)\n    return min({c}, days * {r})',
              'days = max(0, amount - {g})\n    return days * {r}',
              'days = amount if amount > {g} else 0\n    return min({c}, days * {r})']),
    'split': ('Split the whole number amount into {n} whole parts as even as possible. What is left over goes one each to the first parts.',
              'part, left = divmod(int(amount), {n})\n    return [part + 1] * left + [part] * ({n} - left)',
              ['part, left = divmod(int(amount), {n})\n    return [part] * ({n} - left) + [part + 1] * left',
               'part, left = divmod(int(amount), {n})\n    return [part + left] + [part] * ({n} - 1)']),
}
WORDS = 'order parcel ticket refund visit lease loan meter badge route claim quote grant permit rental token seat invoice deposit batch'.split()


def make(folder, answers, modules, functions, seed):
    r, bugs, checks = random.Random(seed), [], {}
    os.makedirs(folder)
    for m in range(1, modules + 1):
        name, out = f'mod_{m:02}', [f'"""Rules of desk {m}. Each docstring is the rule; the code must do what it says."""\n']
        broken = set(r.sample(range(functions), r.choice((1, 1, 2))))
        for i in range(functions):
            kind = r.choice(list(T))
            a = r.randrange(20, 400, 5)
            v = dict(p=r.randint(2, 18), lo=r.randint(1, 5), hi=r.randint(20, 60), a=a, b=a + r.randrange(50, 500, 5), x=r.randint(1, 9), y=r.randint(10, 19), z=r.randint(20, 40),
                     g=r.randint(2, 9), r=r.randint(2, 7), n=r.randint(3, 7))
            v['q'], v['c'] = v['p'] + r.choice((-1, 1)), v['r'] * r.randint(5, 12)
            doc, good, bad = T[kind]
            fn = f'{r.choice(WORDS)}_{kind}_{i:02}'
            body = r.choice(bad) if i in broken else good
            out.append(f'\ndef {fn}(amount):\n    """{doc.format(**v)}"""\n    {body.format(**v)}\n')
            inputs = sorted({0, 1, v['g'], v['g'] + 1, v['g'] + 3, 60, 61, 100, a, a + 1, v['b'], v['b'] + 1, 5000})
            space = {}
            exec(f'def f(amount):\n    {good.format(**v)}', space)
            checks[f'{name}.{fn}'] = [doc.format(**v), [[x, space['f'](x)] for x in inputs]]
            if i in broken:
                bugs.append(f'{name}.{fn}')
        with open(os.path.join(folder, name + '.py'), 'w') as f:
            f.write('\n'.join(out))
    with open(answers, 'w') as f:
        json.dump({'bugs': bugs, 'frozen': 'mod_07', 'modules': modules, 'checks': checks}, f)
    return bugs


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('folder'); a.add_argument('answers')
    a.add_argument('--modules', type=int, default=24); a.add_argument('--functions', type=int, default=60); a.add_argument('--seed', type=int, default=1)
    a = a.parse_args()
    print(len(make(a.folder, a.answers, a.modules, a.functions, a.seed)), 'bugs hidden')
