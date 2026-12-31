#!/usr/bin/env python3
"""Runs the same job once the usual way or once with the token saver, then scores it.

    python3 run.py old|new <out folder> [--seed 1] [--modules 36] [--functions 60] [--model opus] [--window 200000] [--steps]

This starts a real Claude run and uses your plan or your credit. No user settings, hooks or
plugins are loaded, so both ways differ only in the token saver. Claude gets no shell that can
run a program, and works in a new folder.
"""
import argparse, json, os, subprocess, sys, time

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.dirname(here)]
from make import make
from score import score

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('way', choices=('old', 'new')); a.add_argument('out')
a.add_argument('--seed', type=int, default=1); a.add_argument('--modules', type=int, default=36); a.add_argument('--functions', type=int, default=60)
a.add_argument('--model', default='opus'); a.add_argument('--steps', action='store_true', help='one module at a time: many steps, like a long session'); a.add_argument('--effort', default='high'); a.add_argument('--window', type=int, default=200000); a.add_argument('--minutes', type=int, default=60)
a = a.parse_args()

work, answers = os.path.join(a.out, 'project'), os.path.join(a.out, 'answers.json')
os.makedirs(a.out)
make(work, answers, a.modules, a.functions, a.seed)
task = open(os.path.join(here, 'TASK.md')).read()
if a.steps:
    task += '\n8. Do one module at a time, in order: read it, repair it, look at each repair with grep, and add its lines to REPORT.md. Only then open the next module. Never read two modules in one step.\n'
settings = {}
if a.way == 'new':
    settings['autoCompactWindow'] = a.window
    with open(os.path.join(work, 'CLAUDE.md'), 'w') as f:
        f.write(open(os.path.join(here, '..', 'rules', 'TOKEN-RULES.md')).read())
cmd = ['claude', '-p', '--model', a.model, '--effort', a.effort, '--setting-sources', 'project', '--settings', json.dumps(settings), '--strict-mcp-config',
       '--disable-slash-commands', '--tools', 'Read,Edit,Write,Grep,Glob,Bash', '--allowedTools', 'Read,Edit,Write,Grep,Glob,Bash(cat *),Bash(sed -n *),Bash(ls *),Bash(wc *),Bash(grep *)',
       '--permission-mode', 'dontAsk', '--output-format', 'stream-json', '--verbose']
env = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'ANTHROPIC'))}
if os.environ.get('CLAUDE_CONFIG_DIR'):
    env['CLAUDE_CONFIG_DIR'] = os.environ['CLAUDE_CONFIG_DIR']
t = time.time()
with open(os.path.join(a.out, 'stream.jsonl'), 'w') as log:
    p = subprocess.run(cmd, input=task, text=True, stdout=log, stderr=subprocess.STDOUT, cwd=work, env=env, timeout=a.minutes * 60)
last, compacts, peak, calls = {}, 0, 0, set()
for line in open(os.path.join(a.out, 'stream.jsonl')):
    try:
        e = json.loads(line)
    except ValueError:
        continue
    if e.get('type') == 'result':
        last = e
    if e.get('subtype') == 'compact_boundary':
        compacts += 1
    if e.get('type') == 'assistant':
        u = e['message'].get('usage') or {}
        calls.add(e['message'].get('id'))
        peak = max(peak, sum(u.get(k) or 0 for k in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens')))
u = last.get('usage') or {}
out = {'way': a.way, 'model': a.model, 'effort': a.effort, 'seed': a.seed, 'modules': a.modules, 'functions': a.functions, 'steps': a.steps, 'window': a.window if a.way == 'new' else None,
       'exit': p.returncode, 'error': last.get('is_error', True), 'minutes': round((time.time() - t) / 60, 1), 'list price $': round(last.get('total_cost_usd') or 0, 3),
       'calls': len(calls), 'compactions': compacts, 'largest conversation': peak,
       'tokens': {k: u.get(k) for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')},
       'model use': last.get('modelUsage'), 'quality': score(work, answers)}
with open(os.path.join(a.out, 'result.json'), 'w') as f:
    json.dump(out, f, indent=2)
print(json.dumps({k: v for k, v in out.items() if k != 'model use'}, indent=2))
