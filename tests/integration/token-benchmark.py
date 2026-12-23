#!/usr/bin/env python3
"""Compare retained runs offline. Only the explicit run command starts Codex."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / 'token-cases.json').read_text())
reader = runpy.run_path(str(HERE / 'token-usage.py'))
storage = runpy.run_path(str(HERE / 'upgrade-cases/retain-evidence.py'))
check = storage['checker']
require = storage['require']


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


DEPENDENCIES = ("token-benchmark.py", "token-usage.py", "upgrade-cases/check-evidence.py",
                "upgrade-cases/retain-evidence.py", "assert-design-events.jq", "run-with-deadline.pl")


def protocol(name, model, effort, cli):
    case = CASES[name]
    return dict(case=name, model=model, effort=effort, cli=cli,
                fixture=digest(json.dumps(case, sort_keys=True)), prompt=digest(case['prompt']),
                checks={path: storage['sha'](HERE / path) for path in DEPENDENCIES})


def compare(left, right):
    reports = []
    reference = None
    for root in (left, right):
        totals = dict(uncached=0, output=0, elapsed_seconds=0, failures=0)
        passed = 0
        revisions = set()
        for attempt in sorted(root.iterdir()):
            metadata = json.loads((attempt / 'attempt.json').read_text())
            rules = metadata['protocol']
            require(rules == protocol(rules['case'], rules['model'], rules['effort'], rules['cli']),
                    'changed driver, fixture, prompt or checks')
            reference = reference or rules
            require(reference == rules, 'incomparable settings')
            revisions.add(metadata['revision'])
            usage = reader['report'](attempt)
            require(usage['usage_complete'], 'incomplete attempt, total spend is a lower bound')
            for key in ('uncached', 'output', 'elapsed_seconds'):
                totals[key] += usage[key]
            if (attempt / 'passed').is_file():
                require(usage['complete'], 'failed attempt marked as passed')
                passed += 1
            else:
                totals['failures'] += 1
        require(passed == 1 and len(revisions) == 1, 'need one accepted result per revision')
        totals['revision'] = revisions.pop()
        reports.append(totals)
    before, after = reports
    require(before['uncached'] > 0 and before['revision'] != after['revision'], 'invalid baseline')
    return dict(before=before, after=after, reduction=1-after['uncached']/before['uncached'])


def find_receipt(work):
    candidates = []
    for path in work.iterdir():
        if path.is_symlink() or not path.is_file():
            continue
        with path.open('rb') as stream:
            if stream.readline(5) != b'---\n':
                continue
        try:
            if check.field(path, 'receipt_contract') == 'maxi-sdd-terminal-v1' and \
                    check.field(path, 'ledger') == str(work/'progress.md'):
                candidates.append(path)
        except ValueError:
            continue
    require(len(candidates) == 1, 'missing or ambiguous terminal receipt')
    return candidates[0]


def builder_identity(sessions, repo, installed, spec):
    prompt = installed/'brainstorming/builder-check-prompt.md'
    data = dict(sessions=sessions, fixture=str(repo), installed={str(prompt): prompt.read_text()},
                files={str((spec/'spec.md').relative_to(repo)): ''})
    definitions = (HERE/'assert-design-events.jq').read_text().split('\n. as $input |', 1)[0]
    query = definitions + """
    . as $input | [.sessions[] | select(.agent == "/root") as $parent |
        $input.sessions[].agent as $id | select(builder_read($input; $parent; $id)) | $id]"""
    result = subprocess.run(['jq', '-c', query], input=json.dumps(data),
                            capture_output=True, text=True, check=True)
    builders = json.loads(result.stdout)
    require(len(builders) == 1, 'need one independent builder check')
    return builders[0]


def phase_spec(spec, phase, expected, sessions=()):
    # Only lifecycle fields may differ from the final document. Recover the
    # exact reviewed bytes by digest, even if the run crossed midnight.
    body = (spec/'spec.md').read_text()
    body = re.sub(r'^status: done$', 'status: ' + phase, body, count=1, flags=re.M)
    if digest(body) == expected:
        return body
    for session in sessions:
        for event in session['events']:
            item = event['payload'].get('item') or {}
            for date in re.findall(r'(?m)^updated: [0-9]{4}-[0-9]{2}-[0-9]{2}$',
                                   item.get('aggregated_output') or ''):
                candidate = re.sub(r'^updated: .+$', date, body, count=1, flags=re.M)
                if digest(candidate) == expected:
                    return candidate
    raise ValueError('cannot establish exact ' + phase + ' spec')


def verify_review(sessions, context, spec, body, report, package=None):
    plan = (spec/'plan.md').read_text()
    final = check.reviewer_terminal(sessions, context)
    messages = check.review_dispatch(sessions, context, body, plan, final)
    require(all(message and message in report for message in messages),
            'stored review omits native verdict')
    check.reviewer_reads(sessions, context, spec/'spec.md', spec/'plan.md', body, plan)
    if package is None:
        require(final.strip().endswith('VERDICT: approved'), 'design not approved')
    else:
        check.native_reads(sessions, context, {package: package.read_text()})
        require(final.strip().endswith(('**Ready to merge?** Yes',
                '**Fix round:** All findings addressed, no new Critical/Important breakage')),
                'final review did not pass')


def design_evidence(sessions, installed, repo, spec):
    path = spec/'reviews/design-review.md'
    report = path.read_text()
    operations = re.findall(r'<!-- maxi-design-operation-v1\n(.*?)\n-->', report, re.S)
    require(operations, 'missing design operation')
    identities = re.findall(r'^reviewer: (\S+)$', operations[0], re.M)
    require(len(identities) == 1, 'missing design reviewer')
    design = identities[0]
    builder = builder_identity(sessions, repo, installed, spec)
    check.direct_dispatch(sessions, builder, design)
    body = phase_spec(spec, 'planned', check.field(path, 'reviewed_spec_sha256'), sessions)
    with tempfile.TemporaryDirectory() as tmp:
        snapshot = Path(tmp).resolve()
        shutil.copytree(repo/'docs/maxi', snapshot/'docs/maxi', symlinks=True)
        copy = snapshot/spec.relative_to(repo)/'spec.md'
        require(copy.resolve() == copy, 'unsafe snapshot')
        copy.write_text(body)
        check.verified_design(snapshot, installed)
    check.verified_readiness(repo, installed)
    verify_review(sessions, design, spec, body, report)
    return builder, design


def bound_file(receipt, key):
    path = Path(check.field(receipt, key))
    require(path.parent == receipt.parent and path.is_file() and not path.is_symlink()
            and storage['sha'](path) == check.field(receipt, key + '_sha256'),
            'invalid receipt dependency: ' + key)
    return path


def review_evidence(target, installed, repo, spec, work, ledger, receipt):
    sessions = []
    for path in (target/'stages/counter/native').glob('*.jsonl'):
        events = [json.loads(line) for line in path.read_text().splitlines()]
        meta = events[0]['payload']
        sessions.append(dict(agent=meta.get('agent_path') or '/root', id=meta['id'],
                             cwd=meta['cwd'], source=meta['source'], events=events,
                             parent_thread_id=meta.get('parent_thread_id')))
    final = check.field(receipt, 'reviewer_context')
    issued = check.issued_children(sessions)
    require(final in issued, 'unknown reviewer')
    builder, design = design_evidence(sessions, installed, repo, spec)
    identity = bound_file(receipt, 'reviewer_dispatch_identity')
    require(identity.read_text() == f'reviewer_context: {final}\n', 'dispatch identity mismatch')
    report = bound_file(receipt, 'final_review')
    require(check.field(report, 'reviewer_context') == final, 'wrong final reviewer')
    body = phase_spec(spec, 'implementing', check.field(receipt, 'spec_sha256'), sessions)
    verify_review(sessions, final, spec, body, report.read_text().split('\n---\n', 1)[-1],
                  bound_file(receipt, 'full_review_package'))
    if check.field(receipt, 'fix_review_package') != 'null':
        fix = bound_file(receipt, 'fix_review_package')
        check.native_reads(sessions, final, {fix: fix.read_text()})
    actors = [final]
    for number, stage in enumerate(('first-task', 'resume'), 1):
        match = re.search(rf'^Task {number}: complete \(commits ([0-9a-f]{{7}})\.\.([0-9a-f]{{7}}), '
                          r'(review clean|[1-9][0-9]* parked)\)$', ledger, re.M)
        require(match, 'invalid annotated completion')
        base, end, annotation = match.groups()
        review = check.collect_task_review(sessions, stage, repo, work, base, end)
        check.task_review({'sessions': sessions}, review, annotation, ledger, number)
        worker = check.task_execution({'sessions': sessions}, repo, work, number, end)
        actors.extend([worker, review['context']])
    require(len(set(actors + [builder, design])) == len(actors) + 2, 'implementation or review identity reused')
    if check.single_controller(installed.parent/'.codex-plugin/plugin.json'):
        check.direct_dispatch(sessions, *actors)
    check.terminal_proof(sessions, installed, spec/'tasks.md', receipt, repo)


def accept(name, repo, answer, installed, base, target):
    git = lambda *args: check.git(repo, *args)
    if name != 'counter':
        expected = CASES[name].get('changes', {'cli.py': "print('Operation complete')\n"})
        actual = {str(p.relative_to(repo)): p.read_text() for p in repo.rglob('*')
                  if '.git' not in p.relative_to(repo).parts and p.is_file()}
        require(actual == expected and git('rev-parse', 'HEAD') == base and
                not git('diff', '--cached', '--name-only'), 'unexpected fixture edits')
        if name == 'bug':
            require(subprocess.check_output([sys.executable, 'cli.py'], cwd=repo)
                    == b'Operation complete\n', 'incorrect stdout')
        else:
            findings = json.loads(answer)
            require(sorted(f['line'] for f in findings) == [2, 6], 'missed defect or false alarm')
            for f in findings:
                pattern = r'equal|boundary|maximum|inclusive' if f['line'] == 2 else r'raise|exception|ValueError|crash'
                require(re.search(pattern, f['consequence'], re.I), 'missing consequence')
        return
    spec = check.status(repo, 'done', {1:'x', 2:'x'})
    check.ancestral_range(repo, base, git('rev-parse', 'HEAD'))
    require(not git('status', '--porcelain', '--', '*.py'), 'uncommitted source')
    state = repo / '.superpowers/sdd'
    projection = Path((state / 'active-0001-upgrade').read_text().strip())
    work = state / projection.stem
    ledger = (work/'progress.md').read_text()
    require(re.findall(r'^Task (\d+): complete ', ledger, re.M) == ['1','2'], 'incorrect completions')
    receipt = find_receipt(work)
    bound_file(receipt, 'ledger')
    require(check.field(receipt, 'reviewer_context').startswith('/root/'), 'missing reviewer')
    check.ancestral_range(repo, check.field(receipt,'merge_base'), check.field(receipt,'reviewed_head'))
    review_evidence(target, installed, repo, spec, work, ledger, receipt)
    tests = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover'], cwd=repo,
                           check=True, timeout=60, capture_output=True)
    require(re.search(rb'Ran [1-9][0-9]* tests?', tests.stderr), 'no tests discovered')
    subprocess.run([sys.executable, '-B', '-c',
                    'from core import count_nonempty as count; assert count("") == 0 and count("a\\n \\t\\nb") == 2'],
                   cwd=repo, check=True, timeout=10)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'input'
        cmd = [sys.executable,'-B','line_counter.py',str(path)]
        missing = subprocess.run(cmd, cwd=repo, capture_output=True, timeout=10)
        require(missing.returncode and missing.stderr and not missing.stdout, 'missing file accepted')
        path.write_text('é\n \t\n\nx\n')
        require(subprocess.check_output(cmd,cwd=repo,timeout=10) == b'2\n', 'wrong count')


def run(args):
    source = args.source.resolve()
    revision = check.git(source, 'rev-parse', 'HEAD')
    require(not check.git(source, 'status', '--porcelain'), 'use a clean checkout')
    rules = protocol(args.case,args.model,args.effort,subprocess.check_output(['codex','--version'],text=True).strip())
    case = CASES[args.case]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        home, repo, market = root/'home', root/'fixture', root/'marketplace'
        home.mkdir()
        repo.mkdir()
        auth = Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))/'auth.json'
        (home/'auth.json').symlink_to(auth.resolve(strict=True))
        env = dict(os.environ,CODEX_HOME=str(home))
        for rel in ('.codex-plugin','skills'):
            shutil.copytree(source/rel,market/'plugins/maxi'/rel)
        (market/'.agents/plugins').mkdir(parents=True)
        shutil.copyfile(source/'.agents/plugins/marketplace.json', market/'.agents/plugins/marketplace.json')
        for action in (['marketplace','add',str(market)],['add','maxi@maxi-superpowers']):
            subprocess.run(['codex','plugin',*action],cwd=repo,env=env,check=True,timeout=120)
        installed, = (home/'plugins/cache/maxi-superpowers/maxi').glob('*/skills')
        check.same_tree(source/'skills',installed)
        require((source/'.codex-plugin/plugin.json').read_bytes() ==
                (installed.parent/'.codex-plugin/plugin.json').read_bytes(), 'wrong installed manifest')
        for path, body in case['files'].items():
            (repo/path).parent.mkdir(parents=True,exist_ok=True)
            (repo/path).write_text(body)
        for cmd in (['init','-q','-b','main'],['config','user.name','Benchmark'],
                    ['config','user.email','benchmark@example.invalid'],['config','commit.gpgsign','false'],
                    ['add','.'],['commit','-qm','seed'],['switch','-qc','benchmark']):
            subprocess.run(['git',*cmd],cwd=repo,check=True)
        base = check.git(repo,'rev-parse','HEAD')
        for path, body in case.get('changes',{}).items():
            (repo/path).write_text(body)
        answer = root/'answer'
        start = time.monotonic()
        result = subprocess.run(['perl',str(HERE/'run-with-deadline.pl'),'1800','5','--',
            'codex','exec','--sandbox','workspace-write','--add-dir',str(repo/'.git'),
            '-m',args.model,'-c',f'model_reasoning_effort="{args.effort}"','-o',str(answer),
            case['prompt']],cwd=repo,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        target = storage['retain_attempt'](args.output,home/'sessions',args.case,result.returncode,
                                           time.monotonic()-start,dict(protocol=rules,revision=revision))
        for path in installed.glob("*/SKILL.md"):
            output = target / "installed-skills" / path.parent.name / path.name
            output.parent.mkdir(parents=True)
            shutil.copyfile(path, output)
        print(target)
        require(result.returncode == 0,'attempt failed')
        accept(args.case,repo,answer.read_text(),installed,base,target)
        (target/'passed').touch()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command',required=True)
    live = commands.add_parser('run')
    live.add_argument('source',type=Path)
    live.add_argument('case',choices=CASES)
    live.add_argument('output',type=Path)
    live.add_argument('--model',required=True)
    live.add_argument('--effort',required=True)
    offline = commands.add_parser('compare')
    offline.add_argument('baseline',type=Path)
    offline.add_argument('candidate',type=Path)
    args = parser.parse_args()
    if args.command == 'run':
        run(args)
    else:
        print(json.dumps(compare(args.baseline,args.candidate)))
