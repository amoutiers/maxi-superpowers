"""Offline regression fixtures for usage and attempt retention."""
import json
from pathlib import Path
import runpy
import tempfile
import subprocess
import unittest

HERE = Path(__file__).resolve().parent
reader = runpy.run_path(str(HERE / 'token-usage.py'))
retain = runpy.run_path(str(HERE / 'upgrade-cases/retain-evidence.py'))['retain_attempt']


def event(kind, **payload):
    return json.dumps(dict(type=kind, timestamp='2026-01-01T00:00:00Z', payload=payload)) + '\n'


def count(n):
    return event('event_msg', type='token_count', info={'total_token_usage': dict(
        input_tokens=n, cached_input_tokens=n//2, output_tokens=n//5, reasoning_output_tokens=1)})


benchmark = runpy.run_path(str(HERE / 'token-benchmark.py'))


class Usage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.native = self.root / 'sessions'
        self.native.mkdir()
        self.main = self.native / 'main.jsonl'
        self.main.write_text(event('session_meta', id='main') + count(10))
        self.child = self.native / 'child.jsonl'

    def spawn(self):
        self.main.write_text(self.main.read_text() +
            event('response_item', type='function_call', name='spawn_agent', call_id='1') +
            event('response_item', type='function_call_output', call_id='1',
                  output=json.dumps({'task_name': '/root/worker'})))
        self.child.write_text(event('session_meta', id='child', parent_thread_id='main',
                                    agent_path='/root/worker') + count(20))

    def capture(self, code=0):
        return retain(self.root / 'runs', self.native, 'counter', code, 1, {})

    def test_resume(self):
        self.spawn()
        run = self.capture()
        resume = run / 'stages/resume/native'
        resume.mkdir(parents=True)
        (resume / self.main.name).write_text(self.main.read_text() + count(10) + count(30))
        (run / 'stages.json').write_text(json.dumps([dict(name=n, exit_code=0)
                                                    for n in ('counter', 'resume')]))
        report = reader['report'](run)
        self.assertEqual((report['uncached'], report['output'], report['agents']), (25, 10, 2))
        self.assertEqual(report['rows'][-1]['input'], 20)

    def test_resume_needs_its_own_counters(self):
        run = self.capture()
        resume = run / 'stages/resume/native'
        resume.mkdir(parents=True)
        path = resume / self.main.name
        path.write_text(self.main.read_text() + event('event_msg', type='task_complete'))
        (run / 'stages.json').write_text(json.dumps([dict(name=n, exit_code=0)
                                                    for n in ('counter', 'resume')]))
        with self.assertRaises(ValueError):
            reader['report'](run)
        path.write_text(self.main.read_text())
        self.assertEqual(reader['report'](run)['input'], 10)

    def test_retry_spend(self):
        for label in ('before', 'after'):
            meta = dict(protocol=benchmark['protocol']('bug', 'test', 'low', 'offline'),
                        revision=label)
            target = retain(self.root / label, self.native, 'bug', 0, 3, meta)
            (target / 'passed').touch()
        failed = retain(self.root / 'after', self.native, 'bug', 124, 2, meta)
        args = self.root / 'before', self.root / 'after'
        result = benchmark['compare'](*args)
        self.assertEqual(result['after'], dict(uncached=10, output=4, elapsed_seconds=5,
                                              failures=1, revision='after'))
        self.assertEqual(result['reduction'], -1)
        (failed / 'stages/bug/native/main.jsonl').write_text(event('session_meta', id='main'))
        with self.assertRaises(ValueError):
            benchmark['compare'](*args)

    def test_receipt_identity(self):
        path = self.root / 'receipt.md'
        payload = '---\nreceipt_contract: maxi-sdd-terminal-v1\nledger: ' + str(self.root/'progress.md') + '\n---\n'
        path.write_text(payload)
        other = self.root / 'terminal-receipt.md'
        other.write_text(payload.replace('progress.md', 'another.md'))
        self.assertEqual(benchmark['find_receipt'](self.root), path)
        other.write_text(payload)
        with self.assertRaises(ValueError):
            benchmark['find_receipt'](self.root)

    def test_version_gate(self):
        manifest = self.root/'installed-plugin.json'
        for version, expected in [('2.9.2', False), ('2.10.0', True), ('3.0.0', True)]:
            manifest.write_text(json.dumps(dict(name='maxi', version=version)))
            self.assertEqual(benchmark['check'].single_controller(manifest), expected)
        manifest.write_text('{}')
        with self.assertRaises(ValueError):
            benchmark['check'].single_controller(manifest)

    def test_review_needs_dispatch_inputs_and_native_verdict(self):
        record = runpy.run_path(str(HERE/'upgrade-cases/test-checker.py'))['record_stage']
        context = '/root/reviewer'
        final = 'Report\n**Ready to merge?** Yes'
        spec = self.root/'spec.md'
        plan = self.root/'plan.md'
        package = self.root/'package.diff'
        plan.write_text('reviewed plan')
        package.write_text('reviewed diff')
        record(self.root, None, 'final', [], 'thread',
               (context, 'reviewed spec', plan.read_text(), final),
               reviewer_paths=[(spec, 'reviewed spec'), (plan, plan.read_text()),
                               (package, package.read_text())])
        sessions = json.loads((self.root/'stages/final/sessions.json').read_text())
        def verify(report):
            benchmark['verify_review'](sessions, context, self.root, 'reviewed spec', report, package)
        verify(final)
        with self.assertRaisesRegex(ValueError, 'omits native'):
            verify('**Ready to merge?** Yes')
        package.write_text('substituted diff')
        with self.assertRaisesRegex(ValueError, 'artifact bytes'):
            verify(final)
        sessions[0]['events'].clear()
        with self.assertRaises(ValueError):
            verify(final)

    def test_missing_builder(self):
        prompt = self.root / 'brainstorming/builder-check-prompt.md'
        prompt.parent.mkdir()
        prompt.write_text('fixture')
        with self.assertRaisesRegex(ValueError, 'independent builder'):
            benchmark['builder_identity']([dict(agent='/root', events=[])],
                                          self.root, self.root, self.root)

    def test_incomplete(self):
        self.spawn()
        self.child.unlink()
        with self.assertRaises(ValueError):
            reader['report'](self.capture())
        self.main.write_text(event('session_meta', id='main') + count(10) + count(5))
        with self.assertRaises(ValueError):
            reader['report'](self.capture())

    def test_unknown_schema_and_missing_counters(self):
        for suffix in (count(10) + event('future_usage'), ''):
            self.main.write_text(event('session_meta', id='main') + suffix)
            with self.assertRaises(ValueError):
                reader['report'](self.capture())

    def test_external_checks(self):
        for name in ('bug', 'review'):
            repo = self.root / name
            repo.mkdir()
            case = benchmark['CASES'][name]
            for filename, body in case['files'].items():
                (repo / filename).write_text(body)
            for cmd in (['init', '-q'], ['add', '.'], ['-c', 'user.name=Fixture', '-c',
                        'user.email=test@example.invalid', 'commit', '--no-gpg-sign', '-qm', 'fixture']):
                subprocess.run(['git', *cmd], cwd=repo, check=True)
            base = benchmark['check'].git(repo, 'rev-parse', 'HEAD')
            if name == 'bug':
                (repo / 'cli.py').write_text("print('Operation complete')\n")
            else:
                (repo / 'limits.py').write_text(case['changes']['limits.py'])
            answer = json.dumps([dict(line=2, consequence='rejects equality'),
                                 dict(line=6, consequence='raises ValueError')])
            benchmark['accept'](name, repo, answer, None, base, None)
            if name == 'bug':
                (repo / 'unrelated').touch()
            with self.assertRaises(ValueError):
                benchmark['accept'](name, repo, '[]', None, base, None)

    def test_changed_prefix(self):
        run = self.capture()
        resume = run / 'stages/resume/native'
        resume.mkdir(parents=True)
        (resume / self.main.name).write_text(event('session_meta', id='main') + count(20))
        (run / 'stages.json').write_text(json.dumps([dict(name=n, exit_code=0)
                                                    for n in ('counter', 'resume')]))
        with self.assertRaises(ValueError):
            reader['report'](run)

    def test_compare(self):
        for label in ('before', 'after'):
            rules = benchmark['protocol']('bug', 'test', 'low', 'offline')
            meta = dict(protocol=rules, revision=label)
            target = retain(self.root / label, self.native, 'bug', 0, 3, meta)
            (target / 'passed').touch()
        args = self.root / 'before', self.root / 'after'
        self.assertEqual(benchmark['compare'](*args)['reduction'], 0)
        for dependency in ('token-usage.py', 'upgrade-cases/check-evidence.py'):
            checks = dict(rules['checks'])
            self.assertIn(dependency, checks)
            checks[dependency] = 'changed'
            (target/'attempt.json').write_text(json.dumps(dict(meta, protocol=dict(rules, checks=checks))))
            with self.assertRaises(ValueError):
                benchmark['compare'](*args)
        for key in ('prompt', 'checks'):
            changed = dict(meta, protocol=dict(rules, **{key: 'modified'}))
            (target / 'attempt.json').write_text(json.dumps(changed))
            with self.assertRaises(ValueError):
                benchmark['compare'](*args)

    def test_independence(self):
        checker = benchmark['check']
        sessions = [dict(agent='/root', events=[])]
        with self.assertRaisesRegex(ValueError, 'self-review'):
            checker.direct_dispatch(sessions, '/root/actor', '/root/actor')
        item = dict(type='CommandExecution', aggregated_output='sibling body')
        sessions[0]['events'].append(dict(payload=dict(item=item)))
        with self.assertRaisesRegex(ValueError, 'sibling'):
            checker.check_lookup(sessions, 'sibling body')

    def test_timeout(self):
        failed = self.capture(124)
        retry = self.capture()
        self.assertNotEqual(failed, retry)
        self.assertTrue(reader['report'](retry)['complete'])
        self.assertFalse(reader['report'](failed)['complete'])
        self.assertEqual(reader['report'](failed)['input'], 10)


if __name__ == '__main__':
    unittest.main()
