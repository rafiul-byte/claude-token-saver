#!/usr/bin/env python3
"""Puts the token saver into Claude Code for every project on this computer, or takes it out.

    python3 install.py            show what would change, change nothing
    python3 install.py --apply    make a backup, then change
    python3 install.py --remove   put back only what this installer changed

It changes three things in ~/.claude (or CLAUDE_CONFIG_DIR): one key in settings.json, one
marked block in CLAUDE.md, and two skill folders. Model and effort stay as they are.
"""
import argparse, json, os, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude')
SETTINGS, MEMORY = os.path.join(HOME, 'settings.json'), os.path.join(HOME, 'CLAUDE.md')
SKILLS = {n: os.path.join(HOME, 'skills', n) for n in ('token-audit', 'best-prompt')}
STATE = os.path.join(HOME, 'token-saver.json')
START, END = '<!-- token-saver: start -->', '<!-- token-saver: end -->'
KEY = 'autoCompactWindow'


def read(path):
    return open(path, encoding='utf-8').read() if os.path.exists(path) else ''


def write(path, text):
    """Whole or not at all, through a link if the file is one."""
    path = os.path.realpath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o600
    with open(path + '.new', 'w', encoding='utf-8') as f:
        f.write(text)
    os.chmod(path + '.new', mode)
    os.replace(path + '.new', path)


def without(text):
    if (START in text) != (END in text) or text.count(START) > 1:
        raise SystemExit(f'The token-saver marks in {MEMORY} are damaged. Repair them by hand first. Nothing was changed.')
    if START not in text:
        return text
    a, rest = text.split(START, 1)
    return a.rstrip('\n') + '\n' + rest.split(END, 1)[1].lstrip('\n') if a.strip() else rest.split(END, 1)[1].lstrip('\n')


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--apply', action='store_true'); a.add_argument('--remove', action='store_true')
    a.add_argument('--window', type=int, default=200000, help='tokens at which a conversation is compacted (at least 100000)')
    a = a.parse_args()
    if a.window < 100000:
        raise SystemExit('Claude Code does not take a window below 100000.')
    try:
        settings = json.loads(read(SETTINGS) or '{}')
    except ValueError as e:
        raise SystemExit(f'{SETTINGS} is not valid JSON ({e}). Nothing was changed.')
    memory, state = read(MEMORY), json.loads(read(STATE) or '{}')
    clean = without(memory)
    if a.remove:
        if not state:
            raise SystemExit('The token saver is not installed.')
        if settings.get(KEY) == state['window']:  # his own later value stays
            settings.pop(KEY)
            if state['before'] is not None:
                settings[KEY] = state['before']
        new_memory = clean
    else:
        settings[KEY] = a.window
        new_memory = (clean.rstrip('\n') + '\n\n' if clean.strip() else '') + f'{START}\n{read(os.path.join(HERE, "rules", "TOKEN-RULES.md")).strip()}\n{END}\n'
    old = json.loads(read(SETTINGS) or '{}').get(KEY)
    print(f'settings.json: {KEY} {old} -> {settings.get(KEY)}')
    print('CLAUDE.md:', 'token rules ' + ('taken out' if a.remove else 'up to date' if new_memory == memory else 'written'))
    print('skills', ', '.join(SKILLS) + ':', 'taken out' if a.remove else 'written')
    per_model = [m for m, v in (settings.get('modelSettings') or {}).items() if KEY in v]
    if per_model and not a.remove:
        print('note: these models have a window of their own in modelSettings, which is left alone:', ', '.join(per_model))
    if os.environ.get('CLAUDE_CODE_AUTO_COMPACT_WINDOW'):
        print('note: CLAUDE_CODE_AUTO_COMPACT_WINDOW is set in your shell and wins over the setting')
    if not (a.apply or a.remove):
        print('Nothing was changed. Run again with --apply.')
        return
    ours = state.get('skills', ['token-audit']) if state else []  # the first version had one
    for n, p in SKILLS.items():
        if os.path.exists(p) and n not in ours:
            raise SystemExit(f'{p} is there already and is not ours. Nothing was changed.')
    keep = os.path.join(HOME, 'backups', 'token-saver-' + time.strftime('%Y%m%d-%H%M%S'))
    os.makedirs(keep, mode=0o700, exist_ok=True)
    for f in (SETTINGS, MEMORY):
        if os.path.exists(f):
            shutil.copy2(f, keep)
    write(SETTINGS, json.dumps(settings, indent=2, ensure_ascii=False) + '\n')
    write(MEMORY, new_memory)
    for n in ours:
        shutil.rmtree(SKILLS[n], ignore_errors=True)
    if a.remove:
        os.remove(STATE)
    else:
        for n, p in SKILLS.items():
            shutil.copytree(os.path.join(HERE, 'skills', n), p)
        shutil.copy2(os.path.join(HERE, 'audit.py'), SKILLS['token-audit'])
        write(STATE, json.dumps({'window': a.window, 'skills': list(SKILLS), 'before': state.get('before') if state else old}))
    print('Done. Backup:', keep)


if __name__ == '__main__':
    main()
