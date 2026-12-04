"""Bounded local task controller; trusted commands only, not a security sandbox."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time


class Blocked(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Blocked(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def project_file(root, name):
    require(isinstance(name, str) and re.fullmatch(r'[A-Za-z0-9._/-]+', name) and
            all(part not in ('', '.', '..') for part in name.split('/')), 'Invalid project path')
    path = root / name
    require(path.resolve(strict=True) == path and path.is_file(), 'Missing or linked project file: ' + name)
    return path


def argv(value):
    require(isinstance(value, list) and value and all(isinstance(arg, str) and arg.strip() and '\0' not in arg for arg in value), 'Invalid command argv')
    return value


def load_config(config, root):
    raw = config.read_bytes()
    data = json.loads(raw)
    require(data['version'] == 1 and data['tier'] in ('T0', 'T1', 'T2'), 'Unsupported task tier (T3 requires manual workflow)')
    require(isinstance(data['task'], str) and 0 < len(data['task']) <= 4000, 'Invalid task')
    for key, low, high in [('maxCorrections', 0, 3), ('maxSeconds', 1, 3600), ('stepSeconds', 1, 900)]:
        require(type(data[key]) is int and low <= data[key] <= high, 'Invalid ' + key)
    require(isinstance(data['protected'], list) and isinstance(data['editable'], list) and data['editable'], 'Explicit file lists required')
    protected = {project_file(root, p) for p in [data['criteria'], *data['protected']]}
    editable = {project_file(root, p) for p in data['editable']}
    require(not protected & editable and config not in editable, 'Protected and editable paths overlap')
    criteria = project_file(root, data['criteria']).read_text(encoding='utf-8')
    require(0 < len(criteria.strip()) <= 32000, 'Missing or oversized criteria')
    argv(data['developer']); argv(data['reviewer'])
    require(data['developer'] != data['reviewer'], 'Separate review command required')
    checks = data['checks']
    require(isinstance(checks, dict) and checks and len(checks) <= 20, 'Invalid checks')
    for key, command in checks.items():
        require(re.fullmatch(r'[a-z0-9-]+', key), 'Invalid check ID'); argv(command)
    selected = data['iteration']
    require(isinstance(selected, list) and selected and len(set(selected)) == len(selected) and all(key in checks for key in selected), 'Invalid iteration checks')
    protected_hashes = {p: digest(p) for p in protected}
    protected_hashes[config] = hashlib.sha256(raw).hexdigest()
    return data, criteria, protected_hashes, editable


class Controller:
    def __init__(self, root, output, config):
        self.root, self.output = root, output
        self.data, self.criteria, self.protected, self.editable = load_config(config, root)
        self.started = time.monotonic()
        self.events = []
        self.corrections = 0
        self.calls = 0

    def guard(self):
        for path, expected in self.protected.items():
            require(path.resolve(strict=True) == path and digest(path) == expected, 'Protected input changed: ' + path.name)
        require(time.monotonic() - self.started < self.data['maxSeconds'], 'Task time budget exhausted')

    def execute(self, role, command, payload=None, readonly=False):
        self.guard()
        before = {p: digest(p) for p in self.editable} if readonly else {}
        self.calls += 1
        stdout = self.output / f'{self.calls:03d}-{role}.stdout.log'
        stderr = self.output / f'{self.calls:03d}-{role}.stderr.log'
        remaining = self.data['maxSeconds'] - (time.monotonic() - self.started)
        start = time.monotonic()
        event = {'role': role, 'argv': command, 'stdout': stdout.name, 'stderr': stderr.name}
        self.events.append(event)
        try:
            with stdout.open('xb') as out, stderr.open('xb') as err:
                result = subprocess.run(command, cwd=self.root, input=json.dumps(payload) if payload is not None else '', text=True, encoding='utf-8', stdout=out, stderr=err, timeout=min(self.data['stepSeconds'], remaining), shell=False)
            event['exitCode'] = result.returncode
        except (OSError, subprocess.TimeoutExpired) as error:
            event['error'] = type(error).__name__
            raise Blocked(role + ' unavailable or timed out') from error
        finally:
            event['seconds'] = round(time.monotonic() - start, 3)
        self.guard()
        require(all(p.resolve(strict=True) == p and digest(p) == value for p, value in before.items()), role + ' modified a declared source file')
        return result.returncode, stdout

    def adapter(self, role, failures):
        payload = {'role': role, 'task': self.data['task'], 'criteria': self.criteria,
                   'editable': self.data['editable'], 'protected': [self.data['criteria'], *self.data['protected']],
                   'correction': self.corrections, 'failures': failures, 'evidenceDirectory': str(self.output)}
        code, output = self.execute(role, self.data[role], payload, readonly=role == 'reviewer')
        require(code == 0 and output.stat().st_size <= 65536, role + ' failed or exceeded response size')
        report = json.loads(output.read_text(encoding='utf-8'))
        require(isinstance(report, dict) and report.get('status') in (('done', 'blocked') if role == 'developer' else ('pass', 'fail', 'blocked')), 'Invalid ' + role + ' report')
        require(report['status'] != 'blocked', role + ' requested escalation')
        if role == 'reviewer':
            ids = report.get('findings')
            require(isinstance(ids, list) and all(isinstance(item, str) and re.fullmatch(r'[a-zA-Z0-9_-]{1,80}', item) for item in ids) and (bool(ids) == (report['status'] == 'fail')), 'Invalid review findings')
        return report

    def checks(self, ids):
        failed = []
        for key in ids:
            code, log = self.execute('check-' + key, self.data['checks'][key], readonly=True)
            require(code in (0, 1), 'Check blocked: ' + key)
            if code == 1:
                failed.append({'id': 'check-' + key, 'log': log.name})
        return failed

    def run(self):
        seen = set()
        failures = []
        while True:
            self.adapter('developer', failures)
            failures = self.checks(self.data['iteration'])
            if not failures:
                # Full checks run together even when they overlap iteration checks.
                failures = self.checks(self.data['checks'])
            if not failures:
                report = self.adapter('reviewer', [])
                failures = [{'id': 'review-' + item, 'log': self.events[-1]['stdout']} for item in report['findings']]
            if not failures:
                return 'ready_for_human_review'
            signature = tuple(sorted({failure['id'] for failure in failures}))
            require(signature not in seen, 'Repeated failure set: ' + ', '.join(signature))
            seen.add(signature)
            require(self.corrections < self.data['maxCorrections'], 'Correction limit exhausted')
            self.corrections += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root'); parser.add_argument('config'); parser.add_argument('output')
    parser.add_argument('--execute', action='store_true', help='Authorize reviewed local commands')
    args = parser.parse_args()
    controller = None
    status, reason = 'blocked', None
    try:
        root, config, output = Path(args.root).resolve(strict=True), Path(args.config).resolve(strict=True), Path(args.output).resolve()
        require(root.is_dir() and not output.is_relative_to(root) and not output.exists(), 'Use a new evidence directory outside the project')
        controller = Controller(root, output, config)
        if not args.execute:
            print(json.dumps({'status': 'preview', 'task': controller.data['task'], 'checks': list(controller.data['checks']), 'maxCorrections': controller.data['maxCorrections'], 'maxSeconds': controller.data['maxSeconds']}))
            return 0
        output.mkdir(mode=0o700, parents=False)
        status = controller.run()
    except (Blocked, OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        reason = str(error)
    result = {'status': status, 'reason': reason, 'corrections': controller.corrections if controller else 0,
              'events': controller.events if controller else [], 'releaseApproved': False}
    if controller and args.execute and controller.output.is_dir():
        with (controller.output / 'summary.json').open('x', encoding='utf-8') as file:
            json.dump(result, file, indent=2)
    print(json.dumps(result))
    return 0 if status == 'ready_for_human_review' else 2


if __name__ == '__main__':
    sys.exit(main())
