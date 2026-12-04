"""Read fresh Codex exec logs and checkpoint chains; never execute commands."""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

CORE = ('input_tokens', 'output_tokens')
OPTIONAL = ('cached_input_tokens', 'reasoning_output_tokens', 'cache_write_input_tokens')
ROLES = ('developer', 'reviewer')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def count(value):
    return type(value) is int and value >= 0


def number(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def inside(root, path):
    path = Path(path).resolve(strict=True)
    require(path.is_relative_to(root) and path.is_file(), 'Evidence outside root or not a file')
    return path


def read_usage(path):
    thread, usage, starts, failures = [], [], 0, 0
    with path.open(encoding='utf-8') as source:
        for line in source:
            if not line.strip():
                continue
            event = json.loads(line)
            kind = event['type']
            if kind == 'thread.started':
                thread.append(event['thread_id'])
            elif kind == 'turn.started':
                starts += 1
            elif kind == 'turn.completed':
                usage.append(event['usage'])
            elif kind in ('turn.failed', 'error'):
                failures += 1
    require(len(thread) == len(usage) == starts == 1 and not failures and isinstance(thread[0], str) and thread[0], 'Not a complete fresh single-turn stream')
    values = {key: usage[0].get(key) for key in CORE + OPTIONAL}
    require(all(count(values[k]) for k in CORE) and sum(values[k] for k in CORE) > 0, 'Missing or zero core usage')
    require(all(values[k] is None or count(values[k]) for k in OPTIONAL), 'Invalid optional usage')
    require((values['cached_input_tokens'] or 0) <= values['input_tokens'] and (values['reasoning_output_tokens'] or 0) <= values['output_tokens'], 'Invalid token subsets')
    return thread[0], values


def chain(root, checkpoint):
    seen, result = set(), []
    path = inside(root, checkpoint)
    while True:
        require(path not in seen and len(seen) < 100, 'Checkpoint cycle or excessive chain')
        seen.add(path)
        data = read_json(path)
        require(data['version'] == 1 and data['status'] in ('blocked', 'ready_for_human_review') and isinstance(data['events'], list) and count(data['totalDeveloperAttempts']) and number(data['totalSeconds']), 'Invalid checkpoint')
        result.append((path, data))
        prev = data['previous']
        if prev is None:
            break
        path = inside(root, prev['checkpoint'])
        require(hashlib.sha256(path.read_bytes()).hexdigest() == prev['sha256'], 'Checkpoint hash mismatch')
    result.reverse()
    attempts, seconds = 0, 0
    for i, (_, data) in enumerate(result):
        require(data['root'] == result[0][1]['root'] and (i == len(result)-1 or data['status'] == 'blocked'), 'Invalid checkpoint lineage')
        attempts += sum(e['role'] == 'developer' for e in data['events'])
        require(attempts == data['totalDeveloperAttempts'] and data['totalSeconds'] >= seconds, 'Inconsistent checkpoint counters')
        seconds = data['totalSeconds']
    return result


def usage_report(segments):
    """Segments are (private directory, controller events); count each fresh thread once."""
    expected, observed, seen, issues = 0, [], set(), []
    for directory, events in segments:
        for role in ROLES:
            calls = [e for e in events if e['role'] == role]
            expected += len(calls)
            paths = sorted(directory.glob('codex-' + role + '-*/events.jsonl'))
            if len(paths) != len(calls):
                issues.append('log-count mismatch: ' + role)
            if any(e.get('exitCode') != 0 for e in calls):
                issues.append('unsuccessful adapter: ' + role)
            for path in paths:
                try:
                    thread, values = read_usage(inside(directory.resolve(), path))
                    require(thread not in seen, 'Duplicate thread')
                    seen.add(thread)
                    observed.append(values)
                except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError):
                    issues.append('invalid/incomplete/duplicate stream: ' + role)
    complete = len(observed) == expected and not issues
    totals = {k: sum(v[k] for v in observed) if observed and all(v[k] is not None for v in observed) else None for k in CORE + OPTIONAL}
    total = sum(totals[k] for k in CORE) if observed else (0 if complete else None)
    return dict(scope='controller-codex-adapters-only', complete=complete, expectedInvocations=expected, observedInvocations=len(observed), observedTokens=total, totalTokens=total if complete else None, usage=totals, issues=issues)


def check_budget(segments, cap):
    require(type(cap) is int and cap > 0, 'Invalid observed token cap')
    report = usage_report(segments)
    require(report['complete'], 'Observed token budget: usage incomplete; stop before next invocation')
    require(report['totalTokens'] < cap, 'Observed token budget reached; stop before next invocation')
    return report['totalTokens']


def collect(root, checkpoint):
    segments = chain(root, checkpoint)
    final = segments[-1][1]
    report = usage_report([(path.parent, data['events']) for path, data in segments])
    report.update(segments=len(segments), status=final['status'], activeSeconds=final['totalSeconds'], developerAttempts=final['totalDeveloperAttempts'], corrections=max(0, final['totalDeveloperAttempts']-1), releaseApproved=False)
    return report


def estimate_cost(report, pricing):
    require(isinstance(pricing['model'], str) and pricing['model'].strip() and isinstance(pricing['asOf'], str) and pricing['asOf'].strip(), 'Pricing model/date required')
    rates = [Decimal(str(pricing[key])) for key in ('inputPerMillion', 'cachedInputPerMillion', 'outputPerMillion')]
    require(all(x.is_finite() and x >= 0 for x in rates), 'Invalid rates')
    v = report['usage']
    if not report['complete'] or any(v[k] is None for k in CORE + ('cached_input_tokens',)) or (v['cache_write_input_tokens'] != 0 and not (v['cache_write_input_tokens'] is None and pricing.get('assumeNoCacheWrites') is True)):
        return None
    i, c, o = (v[k] for k in ('input_tokens', 'cached_input_tokens', 'output_tokens'))
    cost = ((i-c)*rates[0] + c*rates[1] + o*rates[2]) / Decimal(1000000)
    return {'estimatedUSD': str(cost), 'model': pricing['model'], 'asOf': pricing['asOf'], 'notSubscriptionCharge': True}


def compare_runs(data):
    require(data['version'] == 1 and isinstance(data['runs'], list) and data['runs'], 'Invalid benchmark')
    groups, ids = {}, set()
    for run in data['runs']:
        require(all(isinstance(run[k], str) and run[k].strip() for k in ('runId', 'case', 'variant', 'contextKey', 'usageScope')), 'Invalid run labels')
        require(run['runId'] not in ids and type(run['accepted']) is bool and run['tier'] in ('T1', 'T2'), 'Duplicate or invalid run')
        ids.add(run['runId'])
        for field in ('tokens', 'corrections', 'interventions', 'missedDefects'):
            require(run[field] is None or count(run[field]), 'Invalid count: ' + field)
        for field in ('activeSeconds', 'wallSeconds', 'estimatedUSD'):
            require(run[field] is None or number(run[field]), 'Invalid metric: ' + field)
        key = (run['case'], run['contextKey'], run['usageScope'], run['tier'], run['variant'])
        groups.setdefault(key, []).append(run)
    result = []
    for key, runs in sorted(groups.items()):
        accepted = [r for r in runs if r['accepted']]
        def median(field, rows):
            return statistics.median(r[field] for r in rows) if rows and all(r[field] is not None for r in rows) else None
        def per_accepted(field):
            return sum(r[field] for r in runs)/len(accepted) if accepted and all(r[field] is not None for r in runs) else None
        recommendation = None
        if len(accepted) >= 5 and len(accepted)/len(runs) >= .8 and all(r[k] is not None for r in accepted for k in ('activeSeconds', 'corrections', 'tokens')):
            def p90(field):
                return sorted(r[field] for r in accepted)[math.ceil(.9*len(accepted))-1]
            recommendation = dict(maxSeconds=min(3600,max(1,math.ceil(p90('activeSeconds')*1.25))), maxCorrections=min(3,p90('corrections')), observedTokenCap=max(1,math.ceil(p90('tokens')*1.25)), advisoryOnly=True)
        result.append(dict(case=key[0], contextKey=key[1], usageScope=key[2], tier=key[3], variant=key[4], runs=len(runs), accepted=len(accepted), acceptanceRate=len(accepted)/len(runs), medianAcceptedTokens=median('tokens',accepted), medianAcceptedActiveSeconds=median('activeSeconds',accepted), medianAcceptedWallSeconds=median('wallSeconds',accepted), medianAcceptedCorrections=median('corrections',accepted), medianInterventions=median('interventions',runs), medianMissedDefects=median('missedDefects',runs), tokensPerAccepted=per_accepted('tokens'), estimatedUSDPerAccepted=per_accepted('estimatedUSD'), budgetRecommendation=recommendation))
    for group in result:
        baseline = next((r for r in result if r['variant'] == 'A' and all(r[k] == group[k] for k in ('case', 'contextKey', 'usageScope', 'tier'))), None)
        group['versusA'] = None
        if baseline and group['variant'] != 'A':
            def reduction(field):
                a, b = baseline[field], group[field]
                return round((a-b)/a*100, 2) if a is not None and a > 0 and b is not None else None
            group['versusA'] = {k: reduction(k) for k in ('tokensPerAccepted', 'estimatedUSDPerAccepted', 'medianAcceptedWallSeconds')}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    collect_parser = sub.add_parser('collect')
    collect_parser.add_argument('root'); collect_parser.add_argument('checkpoint'); collect_parser.add_argument('--pricing')
    sub.add_parser('compare').add_argument('manifest')
    args = parser.parse_args()
    try:
        if args.action == 'collect':
            result = collect(Path(args.root).resolve(strict=True), Path(args.checkpoint))
            if args.pricing:
                result['pricing'] = estimate_cost(result, read_json(Path(args.pricing)))
        else:
            result = compare_runs(read_json(Path(args.manifest)))
        print(json.dumps(result, indent=2, allow_nan=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError, InvalidOperation, OverflowError) as error:
        print(json.dumps({'status':'blocked', 'reason':type(error).__name__}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
