import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from operational import compile_contract

SCRIPT = Path(__file__).with_name('operational.py')


def cmd(code):
    return [sys.executable, '-c', code]


class MeteredTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.project = self.root / 'project'; self.project.mkdir()
        self.config = self.root / 'contract.json'
        (self.project/'criteria.txt').write_text('Synthetic criteria', encoding='utf-8')
        (self.project/'source.txt').write_text('ok', encoding='utf-8')
        self.proposal = dict(tier='T2',task='Synthetic task',criteria='criteria.txt',editable=['source.txt'],protected=[])
        adapter = "import json,sys,uuid; from pathlib import Path; p=json.load(sys.stdin); role=p['role']; d=Path(p['evidenceDirectory'])/('codex-'+role+'-'+str(uuid.uuid4())); d.mkdir(); (d/'events.jsonl').write_text('\\n'.join(map(json.dumps,[{'type':'thread.started','thread_id':d.name},{'type':'turn.started'},{'type':'turn.completed','usage':{'input_tokens':100,'output_tokens':20}}]))+'\\n'); print(json.dumps({'status':'done'} if role=='developer' else {'status':'pass','findings':[]}))"
        self.policy = dict(version=1,protected=[],developer=cmd(adapter),reviewer=cmd(adapter+' # reviewer'),checks={'test':cmd('print(1)')})

    def invoke(self, action, name, *flags):
        proc = subprocess.run([sys.executable,str(SCRIPT),action,str(self.project),str(self.config),str(self.root/name),*flags],capture_output=True,text=True,timeout=20)
        return proc.returncode,json.loads(proc.stdout)

    def test_cap_stops_review_and_is_inherited_on_resume(self):
        compile_contract(self.project,self.proposal,self.policy,self.config)
        code, report=self.invoke('run','first','--max-observed-tokens','120','--execute')
        self.assertEqual((code,report['resumable'],report['observedUsage']['totalTokens']),(2,True,120))
        self.assertNotIn('reviewer',[e['role'] for e in report['events']])
        cp=self.root/'first'/'checkpoint.json'
        flags=['--checkpoint',str(cp),'--reason','Reviewed','--confirm-stopped','--corrections','1']
        code, report=self.invoke('resume','second',*flags,'--execute')
        self.assertEqual(code,2); self.assertFalse((cp.parent/'resume.claimed').exists())
        code, report=self.invoke('resume','second',*flags,'--max-observed-tokens','400','--execute')
        self.assertEqual((code,report['status'],report['observedUsage']['totalTokens']),(0,'ready_for_human_review',360))
        self.assertFalse(report['releaseApproved'])

    def test_missing_usage_blocks_before_review(self):
        self.policy['developer']=cmd("print('{\"status\":\"done\"}')")
        compile_contract(self.project,self.proposal,self.policy,self.config)
        code,report=self.invoke('run','first','--max-observed-tokens','500','--execute')
        self.assertEqual((code,report['resumable']),(2,False))
        self.assertIn('usage incomplete',report['reason'])
        self.assertEqual(len(report['events']),1)

    def test_last_turn_can_exceed_soft_cap(self):
        compile_contract(self.project,self.proposal,self.policy,self.config)
        code,report=self.invoke('run','first','--max-observed-tokens','150','--execute')
        self.assertEqual((code,report['observedBudgetReached'],report['observedUsage']['totalTokens']),(0,True,240))


if __name__ == '__main__':
    unittest.main()
