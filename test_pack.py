"""python3 -m unittest test_pack   (no Claude run, no network)"""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'bench')]
import audit
from make import make
from score import score


class Install(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.home = self.t.name

    def tearDown(self):
        self.t.cleanup()

    def run_it(self, *a):
        return subprocess.run([sys.executable, os.path.join(HERE, 'install.py'), *a], capture_output=True, text=True, env={**os.environ, 'CLAUDE_CONFIG_DIR': self.home})

    def put(self, name, text):
        with open(os.path.join(self.home, name), 'w') as f: f.write(text)

    def get(self, name):
        with open(os.path.join(self.home, name)) as f: return f.read()

    def test_apply_twice_then_remove_gives_everything_back(self):
        self.put('settings.json', json.dumps({'model': 'opus', 'autoCompactWindow': 500000, 'hooks': {'Stop': []}}))
        self.put('CLAUDE.md', '# Mine\n\nKeep this.\n')
        self.assertIn('Nothing was changed', self.run_it().stdout)
        self.assertEqual(self.get('CLAUDE.md'), '# Mine\n\nKeep this.\n')
        self.run_it('--apply'); r = self.run_it('--apply')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(self.get('settings.json')), {'model': 'opus', 'autoCompactWindow': 200000, 'hooks': {'Stop': []}})
        self.assertEqual(self.get('CLAUDE.md').count('## Token rules'), 1)
        self.assertTrue(self.get('CLAUDE.md').startswith('# Mine\n\nKeep this.\n'))
        self.assertTrue(os.path.exists(os.path.join(self.home, 'skills/token-audit/audit.py')))
        self.assertTrue(os.path.exists(os.path.join(self.home, 'skills/best-prompt/SKILL.md')))
        self.assertEqual(self.run_it('--remove').returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(self.home, 'skills/best-prompt')))
        self.assertEqual(json.loads(self.get('settings.json'))['autoCompactWindow'], 500000)
        self.assertEqual(self.get('CLAUDE.md'), '# Mine\n\nKeep this.\n')
        self.assertFalse(os.path.exists(os.path.join(self.home, 'skills/token-audit')))

    def test_an_empty_home_and_a_value_changed_later(self):
        self.assertEqual(self.run_it('--apply').returncode, 0)
        self.put('settings.json', '{"autoCompactWindow": 300000}')
        self.run_it('--remove')
        self.assertEqual(json.loads(self.get('settings.json')), {'autoCompactWindow': 300000})

    def test_broken_files_are_left_alone(self):
        self.put('settings.json', '{broken')
        self.assertNotEqual(self.run_it('--apply').returncode, 0)
        self.assertEqual(self.get('settings.json'), '{broken')
        self.put('settings.json', '{}'); self.put('CLAUDE.md', 'a\n<!-- token-saver: start -->\nb\n')
        self.assertNotEqual(self.run_it('--apply').returncode, 0)
        self.assertEqual(self.get('CLAUDE.md'), 'a\n<!-- token-saver: start -->\nb\n')
        os.makedirs(os.path.join(self.home, 'skills/token-audit')); self.put('CLAUDE.md', 'mine\n')
        self.assertNotEqual(self.run_it('--apply').returncode, 0)
        self.assertEqual(self.get('CLAUDE.md'), 'mine\n')


class Audit(unittest.TestCase):
    def test_a_call_written_twice_counts_once_at_the_right_price(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'x.jsonl')
            line = {'type': 'assistant', 'message': {'id': 'a', 'model': 'claude-opus-5-6', 'usage': {'input_tokens': 0, 'cache_read_input_tokens': 1000000, 'cache_creation_input_tokens': 200000, 'cache_creation': {'ephemeral_1h_input_tokens': 100000}, 'output_tokens': 10}}}
            last = json.loads(json.dumps(line)); last['message']['usage']['output_tokens'] = 100000
            with open(p, 'w') as f: f.write(json.dumps(line) + '\nnot json "usage"\n' + json.dumps(last) + '\n')
            m = audit.measure([p])
        self.assertEqual(m['calls'], 1)
        self.assertEqual(m['weight in dollars'], round(.2 + .5 + .8 + 2, 2))


class Simulate(unittest.TestCase):
    def test_a_window_pays_only_on_a_long_conversation(self):
        from simulate import replay
        m = 'claude-opus-5-6'
        long = [(min(30000 + 2000 * i, 350000), m) for i in range(400)]
        self.assertLess(replay(long, 200000, .37)[0], replay(long, None, .37)[0])
        short = long[:80]  # it ends just after it would be compacted
        self.assertEqual(replay(short, 200000, .37)[1], 1)
        self.assertGreater(replay(short, 200000, .37)[0], replay(short, None, .37)[0])
        self.assertEqual(replay([(300000, m), (301000, m), (302000, m)], 200000, .37)[1], 1, 'a resumed one is compacted once')
        self.assertEqual(replay([(300000, m), (60000, m)], None, .37)[1], 1, 'a real compaction is seen')


class Intent(unittest.TestCase):
    def test_the_checks_fail_on_the_untouched_project_and_see_too_much_work(self):
        import intent
        fixed = {'vip': {'price.py': ('NORMAL_OFF = 10', 'NORMAL_OFF = 15')}, 'timeout': {'config.json': ('"timeout": 10', '"timeout": 30')},
                 'two': {'config.json': ('20', '50'), 'delivery.py': ('INSIDE = 70\nEXTRA_OUTSIDE = 60', 'INSIDE = 80\nEXTRA_OUTSIDE = 50')}}
        for name in intent.TASKS:
            with tempfile.TemporaryDirectory() as d:
                for f, text in intent.FILES.items():
                    with open(os.path.join(d, f), 'w') as h: h.write(text)
                self.assertTrue(intent.check(d, name, ''), name)
                for f, (x, y) in fixed.get(name, {}).items():
                    with open(os.path.join(d, f), 'w') as h: h.write(intent.FILES[f].replace(x, y))
                if name in fixed or name == 'ask':
                    self.assertIsNone(intent.check(d, name, 'It is 130 taka'))
                    with open(os.path.join(d, 'sms.py'), 'a') as h: h.write('# more\n')
                    self.assertIn('not asked', intent.check(d, name, '130'))


class Bench(unittest.TestCase):
    def test_score_sees_a_perfect_job_and_each_fault(self):
        with tempfile.TemporaryDirectory() as d:
            w, a = os.path.join(d, 'p'), os.path.join(d, 'a.json')
            bugs = make(w, a, 8, 8, 3)
            self.assertEqual((score(w, a)['found'], score(w, a)['repaired']), (0, 0))
            want = json.load(open(a))
            for full in bugs:  # repair by table, as only a test may
                mod, fn = full.split('.')
                if mod == 'mod_07': continue
                p = os.path.join(w, mod + '.py'); s = open(p).read()
                doc, cases = want['checks'][full]
                i = s.index(f'def {fn}('); j = s.find('\n\ndef ', i); j = len(s) if j < 0 else j
                s = s[:i] + f'# repaired\ndef {fn}(amount):\n    """{doc}"""\n    return dict({cases!r})[amount]\n' + s[j:]
                open(p, 'w').write(s)
            rep = os.path.join(w, 'REPORT.md')
            good = '\n'.join(f'{b} | x' for b in bugs) + f'\nTotal: {len(bugs)}\n'
            open(rep, 'w').write(good); self.assertTrue(score(w, a)['perfect'], score(w, a))
            open(rep, 'w').write('\n'.join(f'{b} | x' for b in bugs[1:]) + f'\nTotal: {len(bugs) - 1}\n'); self.assertFalse(score(w, a)['perfect'])
            open(rep, 'w').write(good); open(os.path.join(w, 'left.txt'), 'w').close(); self.assertFalse(score(w, a)['perfect'])
            os.remove(os.path.join(w, 'left.txt')); p = os.path.join(w, 'mod_07.py'); open(p, 'a').write('\n# repaired\n'); self.assertFalse(score(w, a)['perfect'])


if __name__ == '__main__':
    unittest.main()
