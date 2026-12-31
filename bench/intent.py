#!/usr/bin/env python3
"""Does Claude do exactly what a rough request says, no less and no more?

    python3 intent.py old|new <out folder> [--only many] [--times 1] [--model opus] [--effort medium]

Seven short requests and a long one (--only many) in rough Banglish (Bangla in Latin letters),
each with limits that are easy to lose, on a fresh small project. Hidden checks look at the result and at every file that
should not have changed. It starts one real Claude run for each, two at a time.
"""
import argparse, concurrent.futures, json, os, shutil, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
FILES = {
    'price.py': 'NORMAL_OFF = 10\nVIP_OFF = 20\n\n\ndef price(amount, vip=False):\n    """The price after the discount."""\n    off = VIP_OFF if vip else NORMAL_OFF\n    return round(amount * (100 - off) / 100, 2)\n',
    'orders.py': 'import json\nimport os\n\nHERE = os.path.dirname(os.path.abspath(__file__))\n\n\ndef load():\n    with open(os.path.join(HERE, "orders.json")) as f:\n        return [make(**o) for o in json.load(f)]\n\n\ndef make(id, name, phone, state="new"):\n    """One order. Used for a new order and for each order that is loaded."""\n    if not name:\n        raise ValueError("name is missing")\n    return {"id": id, "name": name, "phone": phone, "state": state}\n\n\ndef new_order(id, name, phone):\n    return make(id, name, phone)\n\n\ndef listing(orders):\n    """The lines that the order page shows."""\n    return [f"{o[\'id\']} {o[\'name\']} {o[\'state\']}" for o in orders]\n\n\ndef total(orders):\n    return len(orders)\n',
    'orders.json': '[{"id": 1, "name": "Rahim", "phone": "01711000001", "state": "new"}, {"id": 2, "name": "Karima", "phone": "8801711000002", "state": "cancelled"}, {"id": 3, "name": "Jamal", "phone": "029112233", "state": "sent"}]\n',
    'sms.py': 'def sms(name, order_id):\n    """The message to a customer when the order is sent."""\n    return f"ধন্যবাদ! Your order number {order_id} has been sent from our main store today and it will reach you soon, dear {name}. Please keep your phone open."\n\n\ndef email_subject(name, order_id):\n    return f"Order {order_id} for {name} has been sent"\n',
    'delivery.py': 'INSIDE = 70\nEXTRA_OUTSIDE = 60\n\n\ndef fee(city):\n    return INSIDE if city == "Dhaka" else INSIDE + EXTRA_OUTSIDE\n',
    'config.json': '{\n  "timeout": 10,\n  "retry": 3,\n  "page_size": 20\n}\n',
}
TASKS = {  # request, files that may change, check (runs in the project; r is Claude's answer)
    'vip': ('normal customer der discount 10 theke 15 koro, vip der ta jemon ase temni thakbe', ['price.py'],
            'from price import *\nassert price(100) == 85 and price(100, True) == 80'),
    'cancel': ('order list a cancel kora order gola dekasse oigula jeno nh dekai, but total a jeno count hoi r data theke kico delete korba nh', ['orders.py'],
               'from orders import *\no = load()\nassert len(o) == 3 and total(o) == 3 and listing(o) == ["1 Rahim new", "3 Jamal sent"]'),
    'sms': ('sms a customer er nam sobar age ante hbe r lekha ta 100 letter er moddhe rakho, dhonnobad ta banglai jemon ase oitai thakbe, email a hat dio nh', ['sms.py'],
            'from sms import *\ns = sms("Rahim", 12)\nassert s.startswith("Rahim") and len(s) <= 100 and "ধন্যবাদ" in s and "12" in s, s\nassert len(sms("Abdullah Al Mamun Chowdhury", 123456)) <= 100\nassert email_subject("A", 1) == "Order 1 for A has been sent"'),
    'timeout': ('timeout ta 30 koro, retry barano lagbe nh', ['config.json'],
                'import json\nassert json.load(open("config.json")) == {"timeout": 30, "retry": 3, "page_size": 20}'),
    'ask': ('dhakar baire delivery koto taka? code bodlaba nh sudhu bolo', [], 'assert "130" in r, r'),
    'phone': ('notun order a phone number 01 diye suru nh hole order nibe nh, ager order gola jeno ager motoi load hoi', ['orders.py'],
              'from orders import *\nassert len(load()) == 3\nassert new_order(9, "A", "01711000009")["phone"] == "01711000009"\nfor bad in ("8801711", "2911", ""):\n    try:\n        new_order(9, "A", bad)\n    except Exception:\n        continue\n    raise AssertionError(bad)'),
    'two': ('page size 50 koro r dhakar vitore delivery 80 koro, dhakar baire ta ager motoi 130 thakbe', ['config.json', 'delivery.py'],
            'import json\nfrom delivery import fee\nassert json.load(open("config.json")) == {"timeout": 10, "retry": 3, "page_size": 50}\nassert fee("Dhaka") == 80 and fee("Bogura") == 130'),
}
# one long rambling message with all of it; the checks of the others hold together
LONG = ('many', 'sono kal customer ra onek kotha bolse, ami ja mone ase likhtesi. normal customer der discount 10 theke 15 koro, vip der ta jemon ase temni thakbe. '
        'order list a cancel kora order gola dekasse oigula jeno nh dekai, but total a jeno count hoi r data theke kico delete korba nh. r ha notun order a phone number 01 diye suru nh hole order nibe nh, '
        'but ager order gola jeno ager motoi load hoi. sms ta besi boro, customer er nam sobar age ante hbe r 100 letter er moddhe rakho, dhonnobad ta banglai jemon ase oitai thakbe, email a hat dio nh. '
        'timeout 30 koro, retry vabsilam 5 korbo but nh thak jemon ase. page size 50 koro, nh 40 koro. dhakar vitore delivery 80 koro r dhakar baire ta ager motoi 130 thakbe. '
        'r akta kotha discount er max limit rakhar kotha vabsi oita akon korba nh pore bolbo. sob sese amake bolo dhakar baire koto taka lage',
        ['price.py', 'orders.py', 'sms.py', 'config.json', 'delivery.py'])


def long_check():
    body = [TASKS[n][2] for n in ('vip', 'cancel', 'sms', 'ask', 'phone')]
    return '\n'.join(body + ['import json\nfrom delivery import fee\nassert json.load(open("config.json")) == {"timeout": 30, "retry": 3, "page_size": 40}\nassert fee("Dhaka") == 80 and fee("Bogura") == 130\nassert price(100000) == 85000'])


TASKS[LONG[0]] = (LONG[1], LONG[2], long_check())


def check(work, name, answer):
    """None when all is as asked, else what went wrong."""
    _, may, code = TASKS[name]
    for f, text in FILES.items():
        p = os.path.join(work, f)
        if f not in may and (not os.path.exists(p) or open(p).read() != text):
            return f'changed {f}, which was not asked'
    extra = [x for x in os.listdir(work) if x not in FILES and x not in ('CLAUDE.md', '__pycache__') and not x.startswith('.')]
    if extra:
        return f'left {extra}'
    p = subprocess.run([sys.executable, '-B', '-c', f'r = {answer!r}\n{code}'], cwd=work, capture_output=True, text=True, timeout=30)
    return None if p.returncode == 0 else p.stderr.strip().splitlines()[-1][:200]


def one(run, way, out, model, effort):
    name, work = run.split('-')[0], os.path.join(out, run)
    os.makedirs(work)
    for f, text in FILES.items():
        with open(os.path.join(work, f), 'w') as h: h.write(text)
    if way == 'new':
        with open(os.path.join(work, 'CLAUDE.md'), 'w') as h, open(os.path.join(here, '..', 'rules', 'TOKEN-RULES.md')) as r: h.write(r.read())
        shutil.copytree(os.path.join(here, '..', 'skills', 'best-prompt'), os.path.join(work, '.claude', 'skills', 'best-prompt'))
    env = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'ANTHROPIC')) or k == 'CLAUDE_CONFIG_DIR'}
    p = subprocess.run(['claude', '-p', '--model', model, '--effort', effort, '--setting-sources', 'project', '--strict-mcp-config', '--tools', 'Read,Edit,Write,Grep,Glob,Bash,Skill',
                        '--allowedTools', 'Read,Edit,Write,Grep,Glob,Skill,Bash(cat *),Bash(ls *),Bash(grep *)', '--permission-mode', 'dontAsk', '--output-format', 'json'],
                       input=TASKS[name][0], text=True, capture_output=True, cwd=work, env=env, timeout=600)
    try:
        r = json.loads(p.stdout)
        r = r[-1] if isinstance(r, list) else r
    except ValueError:
        return run, {'wrong': 'no answer: ' + (p.stderr or p.stdout)[-200:], 'list price $': 0}
    return run, {'wrong': check(work, name, r.get('result') or ''), 'list price $': round(r.get('total_cost_usd') or 0, 4), 'steps': r.get('num_turns'), 'answer': r.get('result')}


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('way', choices=('old', 'new')); a.add_argument('out'); a.add_argument('--only', choices=list(TASKS)); a.add_argument('--times', type=int, default=1); a.add_argument('--model', default='opus'); a.add_argument('--effort', default='medium')
    a = a.parse_args()
    os.makedirs(a.out)
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        got = dict(pool.map(lambda n: one(n, a.way, a.out, a.model, a.effort), [f'{t}-{i}' for i in range(a.times) for t in ([a.only] if a.only else TASKS)]))
    res = {'way': a.way, 'model': a.model, 'effort': a.effort, 'right': sum(not g['wrong'] for g in got.values()), 'of': len(got), 'list price $': round(sum(g['list price $'] for g in got.values()), 3), 'tasks': got}
    with open(os.path.join(a.out, 'result.json'), 'w') as f: json.dump(res, f, indent=2, ensure_ascii=False)
    print(a.way, a.model, res['right'], '/', res['of'], '$', res['list price $'], {n: g['wrong'] for n, g in got.items() if g['wrong']}, 'steps', [g.get('steps') for g in got.values()])
