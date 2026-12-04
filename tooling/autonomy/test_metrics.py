import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from metrics import read_usage, usage_report, collect, check_budget, estimate_cost, compare_runs


class MetricsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.segment = self.root / 'first'
        self.segment.mkdir()

    def log(self, directory, role='developer', thread='t1', usage=None, extra=()):
        path = directory / ('codex-' + role + '-' + thread) / 'events.jsonl'
        path.parent.mkdir()
        events = [{'type':'thread.started','thread_id':thread},{'type':'turn.started'}, {'type':'turn.completed','usage':usage if usage is not None else dict(input_tokens=100,cached_input_tokens=40,output_tokens=20,reasoning_output_tokens=8,cache_write_input_tokens=0)}, *extra]
        path.write_text('\n'.join(map(json.dumps, events))+'\n',encoding='utf-8')
        return path

    def events(self, *roles):
        return [dict(role=role,exitCode=0) for role in roles]

    def checkpoint(self, directory, attempts, seconds, events, previous=None, status='blocked'):
        path = directory / 'checkpoint.json'
        path.write_text(json.dumps(dict(version=1,root='synthetic',status=status,events=events,totalDeveloperAttempts=attempts,totalSeconds=seconds,previous=previous)),encoding='utf-8')
        return path

    def test_subsets_not_double_counted(self):
        self.log(self.segment)
        report = usage_report([(self.segment,self.events('developer'))])
        self.assertEqual(report['totalTokens'],120)
        self.assertEqual(report['usage']['reasoning_output_tokens'],8)
        self.assertTrue(report['complete'])

    def test_optional_unknown_not_zero(self):
        self.log(self.segment,usage=dict(input_tokens=20,output_tokens=5))
        report = usage_report([(self.segment,self.events('developer'))])
        self.assertEqual(report['totalTokens'],25)
        self.assertIsNone(report['usage']['cached_input_tokens'])

    def test_incomplete_and_duplicate(self):
        self.log(self.segment)
        second=self.root/'second'; second.mkdir(); self.log(second)
        report=usage_report([(self.segment,self.events('developer')),(second,self.events('developer','reviewer'))])
        self.assertFalse(report['complete']); self.assertIsNone(report['totalTokens']); self.assertEqual(report['observedTokens'],120)

    def test_multiturn_bad_subset_and_failure(self):
        p=self.log(self.segment,extra=({'type':'turn.completed','usage':{}},))
        with self.assertRaises(ValueError): read_usage(p)
        p=self.log(self.segment,thread='bad',usage=dict(input_tokens=1,output_tokens=1,cached_input_tokens=2))
        with self.assertRaises(ValueError): read_usage(p)
        p=self.log(self.segment,thread='failed',extra=({'type':'turn.failed'},))
        with self.assertRaises(ValueError): read_usage(p)

    def test_zero_usage_rejected(self):
        p=self.log(self.segment,usage=dict(input_tokens=0,output_tokens=0))
        with self.assertRaises(ValueError): read_usage(p)

    def test_chain_and_tampering(self):
        self.log(self.segment)
        first=self.checkpoint(self.segment,1,10,self.events('developer'))
        second=self.root/'second';second.mkdir();self.log(second,'reviewer','t2')
        last=self.checkpoint(second,1,15,self.events('reviewer'),dict(checkpoint=str(first),sha256=hashlib.sha256(first.read_bytes()).hexdigest()),'ready_for_human_review')
        report=collect(self.root,last);self.assertEqual((report['totalTokens'],report['activeSeconds'],report['segments']),(240,15,2))
        first.write_text('{}',encoding='utf-8')
        with self.assertRaises(ValueError): collect(self.root,last)

    def test_budget_gate(self):
        self.assertEqual(check_budget([],100),0)
        self.log(self.segment)
        self.assertEqual(check_budget([(self.segment,self.events('developer'))],121),120)
        with self.assertRaisesRegex(ValueError,'reached'): check_budget([(self.segment,self.events('developer'))],120)
        with self.assertRaisesRegex(ValueError,'incomplete'): check_budget([(self.segment,self.events('developer','reviewer'))],500)

    def test_price_estimate(self):
        self.log(self.segment)
        report=usage_report([(self.segment,self.events('developer'))])
        pricing=dict(model='synthetic',asOf='fixture',inputPerMillion=2,cachedInputPerMillion=1,outputPerMillion=10)
        self.assertEqual(estimate_cost(report,pricing)['estimatedUSD'],'0.00036')
        report['usage']['cache_write_input_tokens']=None
        self.assertIsNone(estimate_cost(report,pricing))
        pricing['assumeNoCacheWrites']=True
        self.assertEqual(estimate_cost(report,pricing)['estimatedUSD'],'0.00036')

    def row(self,id,variant='A',accepted=True,tokens=100,context='same'):
        return dict(runId=str(id),case='fixture',variant=variant,contextKey=context,usageScope='same-scope',tier='T2',accepted=accepted,tokens=tokens,corrections=1,interventions=1,missedDefects=0,activeSeconds=20,wallSeconds=30,estimatedUSD=None)

    def test_benchmark_includes_failed_cost_and_matches_context(self):
        result=compare_runs(dict(version=1,runs=[self.row(1),self.row(2,accepted=False),self.row(3,'B',tokens=50),self.row(4,'B',context='other')]))
        a=next(r for r in result if r['variant']=='A');b=next(r for r in result if r['variant']=='B' and r['contextKey']=='same')
        self.assertEqual(a['tokensPerAccepted'],200);self.assertEqual(b['versusA']['tokensPerAccepted'],75)
        self.assertIsNone(next(r for r in result if r['contextKey']=='other')['versusA'])

    def test_recommendations_need_samples_and_complete_metrics(self):
        rows=[self.row(i) for i in range(5)]
        self.assertEqual(compare_runs(dict(version=1,runs=rows))[0]['budgetRecommendation']['observedTokenCap'],125)
        self.assertIsNone(compare_runs(dict(version=1,runs=rows[:4]))[0]['budgetRecommendation'])
        rows[0]['tokens']=None
        result=compare_runs(dict(version=1,runs=rows))[0]
        self.assertIsNone(result['budgetRecommendation']);self.assertIsNone(result['tokensPerAccepted'])

    def test_duplicate_run_id_rejected(self):
        with self.assertRaises(ValueError): compare_runs(dict(version=1,runs=[self.row(1),self.row(1,'B')]))


if __name__ == '__main__':
    unittest.main()
