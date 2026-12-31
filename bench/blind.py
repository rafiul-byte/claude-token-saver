#!/usr/bin/env python3
"""Is the result better with the skill best-prompt? Judged blind.

    python3 blind.py <out folder> [--only page mail] [--pairs 2] [--model opus] [--effort medium]

Each rough request is done twice, as typed and with the skill, by the same model. Then a judge
that sees only the request, the project and two folders named A and B picks one, once in each
order. Real Claude runs: 2 for each pair and 2 for its judge.
"""
import argparse, collections, concurrent.futures, json, os, re, shutil, subprocess

here = os.path.dirname(os.path.abspath(__file__))
SHOP = {
    'README.md': '# Nodi Crafts\n\nA small shop in Dhaka that sells handmade clay and jute things online. Most customers come from Facebook on a phone. Open Saturday to Thursday, 10:00 to 19:00. Phone 01711-000001. Mail hello@nodicrafts.example. Showroom: House 12, Road 5, Dhanmondi.\n',
    'index.html': '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Nodi Crafts</title>\n<link rel="stylesheet" href="style.css">\n</head>\n<body>\n<header class="top"><a class="logo" href="index.html">Nodi Crafts</a><nav><a href="index.html">Home</a></nav></header>\n<main class="wrap">\n<h1>Clay and jute, made by hand</h1>\n<p>Each piece is made in Savar by people we know by name.</p>\n<a class="btn" href="tel:01711000001">Call to order</a>\n</main>\n<footer class="foot">House 12, Road 5, Dhanmondi, Dhaka</footer>\n</body>\n</html>\n',
    'style.css': ':root { --clay: #a4512f; --paper: #fbf6ef; --ink: #2e2320; --line: #e4d8c8; }\nbody { margin: 0; background: var(--paper); color: var(--ink); font: 17px/1.6 Georgia, serif; }\n.top { display: flex; justify-content: space-between; padding: 16px 24px; border-bottom: 1px solid var(--line); }\n.logo { font-weight: 700; color: var(--clay); text-decoration: none; }\n.wrap { max-width: 720px; margin: 0 auto; padding: 48px 24px; }\n.btn { display: inline-block; padding: 12px 20px; background: var(--clay); color: #fff; border-radius: 6px; text-decoration: none; }\n.foot { padding: 24px; border-top: 1px solid var(--line); font-size: 15px; }\n',
    'orders.csv': 'id,date,item,qty,price,area,state\n1,2026-12-01,Clay mug,2,350,Dhaka,delivered\n2,2026-12-02,Jute bag,1,600,Chattogram,delivered\n3,2026-12-05,Clay mug,4,350,Dhaka,returned\n4,2026-12-09,Clay lamp,1,1200,Sylhet,delivered\n5,2026-12-12,Jute bag,3,600,Dhaka,cancelled\n6,2026-12-15,Clay lamp,2,1200,Dhaka,delivered\n7,2026-12-20,Clay mug,1,350,Khulna,late\n8,2026-12-21,Jute rug,1,2500,Chattogram,late\n9,2026-12-23,Clay mug,6,350,Dhaka,delivered\n',
}
TASKS = {
    'page': 'akta contact page banaw amar shop er jonno',
    'mail': 'delivery deri hocce oita bole customer der jonno akta email lekho, delay.txt a rako. discount er kotha bolba nh',
    'report': 'ei mash er order dekhe amak bolo ki obostha, report.md a rako',
    'post': 'clay lamp er jonno akta facebook post lekho post.txt a, dam ta lekhba nh customer jeno inbox kore',
    'plan': 'website a order newar system cai, ki kora jai akta plan dao plan.md a. code akon korba nh',
    'phone': 'phone a website ta khule header ta bhalo lage nh thik koro, rong bodlaba nh',
}
JUDGE = '''A shop owner typed this request to an assistant, in Banglish (Bangla in Latin letters):

<request>{task}</request>

The project as it was is in the folder `before`. Two assistants did the job in the folders `A` and `B`; what each one answered is in answer-A.txt and answer-B.txt. Read the files that matter in all three folders.

Judge as the owner would, by the result in use: is it what was asked, is it right and true to the project's facts, is it complete enough to use today, is it well made. A longer result is not a better one. Things that were not asked for count against it, and so do facts that were made up and limits that were broken.

Answer with one JSON object only: {{"better": "A" or "B" or "same", "A_changed_the_request": true or false, "B_changed_the_request": true or false, "A_score": 0 to 100, "B_score": 0 to 100, "why": "one sentence"}}'''


def claude(prompt, cwd, tools, model, effort):
    env = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'ANTHROPIC')) or k == 'CLAUDE_CONFIG_DIR'}
    p = subprocess.run(['claude', '-p', '--model', model, '--effort', effort, '--setting-sources', 'project', '--strict-mcp-config', '--tools', tools, '--allowedTools', tools, '--permission-mode', 'dontAsk', '--output-format', 'json'],
                       input=prompt, text=True, capture_output=True, cwd=cwd, env=env, timeout=900)
    r = json.loads(p.stdout)
    r = r[-1] if isinstance(r, list) else r
    return r.get('result') or '', r.get('total_cost_usd') or 0


def put(folder):
    os.makedirs(folder)
    for f, t in SHOP.items():
        with open(os.path.join(folder, f), 'w') as h: h.write(t)


def pair(job):
    name, n, out, model, effort = job
    base = os.path.join(out, f'{name}-{n}'); cost, said = {}, {}
    for way in ('plain', 'skill'):
        w = os.path.join(base, way); put(w)
        if way == 'skill':
            shutil.copytree(os.path.join(here, '..', 'skills', 'best-prompt'), os.path.join(w, '.claude', 'skills', 'best-prompt'))
        said[way], cost[way] = claude(('/best-prompt ' if way == 'skill' else '') + TASKS[name], w, 'Read,Edit,Write,Grep,Glob,Skill', model, effort)
        shutil.rmtree(os.path.join(w, '.claude'), ignore_errors=True)
    votes = []
    for order in (('plain', 'skill'), ('skill', 'plain')):
        j = os.path.join(base, 'judge-' + order[0]); put(os.path.join(j, 'before'))
        for letter, way in zip('AB', order):
            shutil.copytree(os.path.join(base, way), os.path.join(j, letter))
            with open(os.path.join(j, f'answer-{letter}.txt'), 'w') as h: h.write(said[way])
        text, _ = claude(JUDGE.format(task=TASKS[name]), j, 'Read,Grep,Glob', model, effort)
        v = json.loads(re.search(r'\{.*\}', text, re.S).group(0)); of = dict(zip('AB', order))
        votes.append({'better': of.get(v['better'], 'same'), 'changed': [of[x] for x in 'AB' if v[f'{x}_changed_the_request']], **{of[x]: v[f'{x}_score'] for x in 'AB'}, 'why': f"A is {order[0]}: {v['why']}"})
    return {'task': name, 'cost': cost, 'votes': votes}


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('out'); a.add_argument('--only', nargs='*', choices=list(TASKS)); a.add_argument('--pairs', type=int, default=2); a.add_argument('--model', default='opus'); a.add_argument('--effort', default='medium')
    a = a.parse_args(); os.makedirs(a.out)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        got = list(pool.map(pair, [(t, i, a.out, a.model, a.effort) for i in range(a.pairs) for t in a.only or TASKS]))
    with open(os.path.join(a.out, 'result.json'), 'w') as h: json.dump(got, h, indent=2, ensure_ascii=False)
    votes = [v for g in got for v in g['votes']]
    print('votes', dict(collections.Counter(v['better'] for v in votes)), 'mean score', {w: round(sum(v[w] for v in votes) / len(votes), 1) for w in ('plain', 'skill')},
          'said to change the request', dict(collections.Counter(w for v in votes for w in v['changed'])), 'list price $', {w: round(sum(g['cost'][w] for g in got), 2) for w in ('plain', 'skill')})
    for g in got:
        for v in g['votes']: print(g['task'], v['better'], v['plain'], v['skill'], v['changed'], '|', v['why'])
