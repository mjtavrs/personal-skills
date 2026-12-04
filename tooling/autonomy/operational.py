"""M7.1: compile reviewed task contracts and run/resume bounded segments."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
import time

from run_task import Blocked, Controller, digest, load_config, require
from metrics import chain, check_budget, usage_report

DEFAULTS = {'T1': (1, 600, 120), 'T2': (3, 1800, 300)}


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write_new(path, data):
    with Path(path).open('x', encoding='utf-8') as file:
        json.dump(data, file, indent=2)
        file.write('\n')


def compile_contract(root, proposal, policy, output):
    allowed = {'tier', 'task', 'criteria', 'editable', 'protected', 'iteration'}
    require(isinstance(proposal, dict) and set(proposal) <= allowed, 'Unexpected proposal fields')
    tier = proposal['tier']
    require(tier in DEFAULTS, 'Only T1/T2 contracts; T0 direct, T3 manual')
    require(policy['version'] == 1, 'Invalid policy version')
    require(isinstance(proposal['protected'], list) and isinstance(policy['protected'], list), 'Protected paths must be lists')
    checks = policy['checks']
    selection = proposal.get('iteration')
    if not isinstance(selection, list) or not selection or any(not isinstance(key, str) or key not in checks for key in selection):
        selection = list(checks)
    corrections, seconds, step = DEFAULTS[tier]
    budgets = policy.get('budgets', {}).get(tier, {})
    data = dict(version=1, tier=tier, task=proposal['task'], criteria=proposal['criteria'],
                protected=list(dict.fromkeys(policy['protected'] + proposal['protected'])),
                editable=proposal['editable'], maxCorrections=budgets.get('maxCorrections', corrections),
                maxSeconds=budgets.get('maxSeconds', seconds), stepSeconds=budgets.get('stepSeconds', step),
                developer=policy['developer'], reviewer=policy['reviewer'], checks=checks,
                iteration=list(dict.fromkeys(selection)))
    require(not output.exists() and not output.is_relative_to(root), 'Use a new private contract outside project')
    with tempfile.TemporaryDirectory() as temp:
        candidate = Path(temp) / 'contract.json'
        write_new(candidate, data)
        load_config(candidate, root)
    write_new(output, data)
    return data


class Segment(Controller):
    def __init__(self, root, output, config):
        super().__init__(root, output, config)
        self.failures = []
        self.previous = None
        self.prior_attempts = 0
        self.prior_seconds = 0
        self.token_cap = None
        self.prior_segments = []

    def snapshot(self):
        paths = set(self.protected) | self.editable
        require(all(p.resolve(strict=True) == p and p.is_file() for p in paths), 'File missing or linked')
        return {str(p): digest(p) for p in sorted(paths)}

    def restore(self, checkpoint, reason, corrections, seconds, step):
        prior = read_json(checkpoint)
        require(not checkpoint.is_relative_to(self.root), 'Checkpoint must be private')
        require(prior['version'] == 1 and prior['status'] == 'blocked' and prior['resumable'] is True, 'Checkpoint is not resumable')
        require(prior['root'] == str(self.root) and prior['files'] == self.snapshot(), 'Workspace or contract drift since checkpoint')
        require(not (checkpoint.parent / 'resume.claimed').exists(), 'Checkpoint already consumed')
        require(isinstance(reason, str) and 0 < len(reason.strip()) <= 1000, 'Resume justification required')
        corrections = self.data['maxCorrections'] if corrections is None else corrections
        seconds = self.data['maxSeconds'] if seconds is None else seconds
        step = self.data['stepSeconds'] if step is None else step
        require(1 <= corrections <= 3 and 1 <= seconds <= 3600 and 1 <= step <= 900, 'Invalid renewed budget')
        self.data.update(maxCorrections=corrections, maxSeconds=seconds, stepSeconds=step)
        self.previous = {'checkpoint': str(checkpoint), 'sha256': digest(checkpoint), 'reason': reason}
        self.prior_attempts = prior['totalDeveloperAttempts']
        self.prior_seconds = prior['totalSeconds']
        self.failures = [{**failure, 'evidenceDirectory': failure.get('evidenceDirectory', str(checkpoint.parent))} for failure in prior['failures']]
        if not self.failures:
            self.failures = [{'id': 'resume-interruption', 'log': checkpoint.name, 'evidenceDirectory': str(checkpoint.parent)}]
        self.corrections = 1

    def configure_budget(self, checkpoint, requested):
        inherited = read_json(checkpoint).get('maxObservedTokens') if checkpoint else None
        self.token_cap = inherited if requested is None else requested
        if self.token_cap is not None:
            require(type(self.token_cap) is int and self.token_cap > 0, 'Invalid observed token cap')
            if checkpoint:
                self.prior_segments = [(path.parent, data['events']) for path, data in chain(self.output.parent.resolve(), checkpoint)]
                check_budget(self.prior_segments, self.token_cap)

    def adapter(self, role, failures):
        if self.token_cap is not None:
            check_budget(self.prior_segments + [(self.output, self.events)], self.token_cap)
        result = super().adapter(role, failures)
        if self.token_cap is not None:
            require(usage_report(self.prior_segments + [(self.output, self.events)])['complete'], 'Observed token budget: usage incomplete; stop before next invocation')
        return result

    def run(self):
        seen = set()
        if self.failures:
            seen.add(tuple(sorted({failure['id'] for failure in self.failures})))
        while True:
            self.adapter('developer', self.failures)
            self.failures = self.checks(self.data['iteration'])
            if not self.failures:
                self.failures = self.checks(self.data['checks'])
            if not self.failures:
                report = self.adapter('reviewer', [])
                self.failures = [{'id': 'review-' + item, 'log': self.events[-1]['stdout']} for item in report['findings']]
            if not self.failures:
                return 'ready_for_human_review'
            signature = tuple(sorted({failure['id'] for failure in self.failures}))
            require(signature not in seen, 'Repeated failure set: ' + ', '.join(signature))
            seen.add(signature)
            require(self.corrections < self.data['maxCorrections'], 'Correction limit exhausted')
            self.corrections += 1

    def finish(self, status, reason):
        elapsed = round(time.monotonic() - self.started, 3)
        attempts = sum(event['role'] == 'developer' for event in self.events)
        files = {}
        try:
            files = self.snapshot()
        except (Blocked, OSError):
            pass
        intact = bool(files) and all(files.get(str(p)) == value for p, value in self.protected.items())
        # Only retry known operational stops; boundary violations or bad reports need a new reviewed run.
        resumable = status == 'blocked' and intact and reason is not None and (
            reason.startswith(('Repeated failure set:', 'Correction limit exhausted', 'Task time budget exhausted', 'Observed token budget reached')) or reason.endswith(' unavailable or timed out'))
        result = dict(version=1, status=status, reason=reason, root=str(self.root), files=files,
                      resumable=resumable, previous=self.previous, failures=self.failures,
                      corrections=self.corrections, totalDeveloperAttempts=self.prior_attempts + attempts,
                      totalCorrections=max(0, self.prior_attempts + attempts - 1),
                      totalSeconds=round(self.prior_seconds + elapsed, 3), events=self.events,
                      budget={key: self.data[key] for key in ('maxCorrections', 'maxSeconds', 'stepSeconds')},
                      releaseApproved=False, maxObservedTokens=self.token_cap)
        if self.token_cap is not None:
            observed = usage_report(self.prior_segments + [(self.output, self.events)])
            result['observedUsage'] = observed
            result['observedBudgetReached'] = observed['observedTokens'] is not None and observed['observedTokens'] >= self.token_cap
        write_new(self.output / 'checkpoint.json', result)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    generate = sub.add_parser('generate')
    for name in ('root', 'proposal', 'policy', 'output'):
        generate.add_argument(name)
    for name in ('run', 'resume'):
        run = sub.add_parser(name)
        for arg in ('root', 'config', 'output'):
            run.add_argument(arg)
        run.add_argument('--execute', action='store_true')
        run.add_argument('--max-observed-tokens', type=int, help='Optional cumulative adapter token threshold; checked between invocations')
        if name == 'resume':
            run.add_argument('--checkpoint', required=True)
            run.add_argument('--reason', required=True)
            run.add_argument('--confirm-stopped', action='store_true')
            for flag in ('corrections', 'seconds', 'step'):
                run.add_argument('--' + flag, type=int)
    args = parser.parse_args()
    try:
        root = Path(args.root).resolve(strict=True)
        output = Path(args.output).resolve()
        require(root.is_dir() and not output.is_relative_to(root) and not output.exists(), 'New private output required')
        if args.action == 'generate':
            compile_contract(root, read_json(args.proposal), read_json(args.policy), output)
            print(json.dumps({'status': 'draft', 'path': str(output)}))
            return 0
        segment = Segment(root, output, Path(args.config).resolve(strict=True))
        checkpoint = None
        if args.action == 'resume':
            checkpoint = Path(args.checkpoint).resolve(strict=True)
            require(args.confirm_stopped, 'Confirm previous processes are stopped and workspace inspected')
            segment.restore(checkpoint, args.reason, args.corrections, args.seconds, args.step)
        segment.configure_budget(checkpoint, args.max_observed_tokens)
        if not args.execute:
            print(json.dumps({'status': 'preview', 'previous': segment.previous, 'contract': segment.data, 'maxObservedTokens': segment.token_cap}))
            return 0
        if checkpoint:
            # Exclusive claim in the operator-owned evidence directory; no silent replay.
            write_new(checkpoint.parent / 'resume.claimed', {'next': str(output), 'reason': args.reason})
        output.mkdir(mode=0o700)
        try:
            status, reason = segment.run(), None
        except (Blocked, OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            status, reason = 'blocked', str(error)
        result = segment.finish(status, reason)
        print(json.dumps(result))
        return 0 if status == 'ready_for_human_review' else 2
    except (Blocked, OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(json.dumps({'status': 'blocked', 'reason': str(error), 'releaseApproved': False}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
