import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

p=Path(__file__).resolve().parents[1]/'team.py'
spec=importlib.util.spec_from_file_location('team',p)
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)

class TeamTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(prefix='codex-team-test-')
  self.repo=Path(self.tmp.name).resolve()
  subprocess.run(['git','init','-q','-b','feat/smoke',str(self.repo)],check=True)
  for key,value in [('user.name','Fixture'),('user.email','fixture@example.test')]: t.git(self.repo,'config',key,value)
  (self.repo/'app.txt').write_text('baseline\n')
  t.git(self.repo,'add','app.txt'); t.git(self.repo,'commit','-qm','fixture')
  old=Path.cwd();os.chdir(self.repo)
  try: out=t.init('smoke',isolated=False)
  finally: os.chdir(old)
  self.d=Path(out['feature_dir']);self.state=t.read(self.d/'state.json')
  for name,body in [('spec.md','Requirement: append hello.\n'),('plan.md','Change app.txt and test it.\n'),('tasks.md','- [ ] T001 Append hello\n')]: (self.d/name).write_text(body)
  (self.repo/'.codex-team/gates.sh').write_text('#!/bin/sh\nexit 0\n')
 def tearDown(self): self.tmp.cleanup()
 def approval(self):
  return {'verdict':'APPROVED','summary':'Checked','findings':[],'previous_findings':[]}
 def fake(self,data=None):
  return patch.object(t,'invoke_reviewer',return_value=subprocess.CompletedProcess([],0,json.dumps({'type':'item.completed','item':{'type':'agent_message','text':json.dumps(data or self.approval())}})+'\n'+json.dumps({'type':'turn.completed','usage':{'output_tokens':10}}),''))
 def approve_plan(self):
  with self.fake(): t.review(self.d,self.repo,self.state,'plan')
 def begin(self): self.approve_plan(); t.start(self.d,self.repo,self.state)
 def test_model_and_effort_are_explicit(self):
  cfg=self.state['config']
  self.assertEqual(cfg['review_provider'],'codex')
  args=t.codex_command(cfg)
  self.assertEqual(args[args.index('--model')+1],'gpt-6.3-astra')
  self.assertIn('model_reasoning_effort="high"',args)
  self.assertEqual(args[args.index('--sandbox')+1],'read-only')
  self.assertIn('approval_policy="never"',args)
  self.approve_plan()
  self.assertEqual(t.reviews(self.d,'plan')[0]['model_usage']['output_tokens'],10)
 def test_legacy_snapshot(self):
  cfg=self.state['config']
  del cfg['review_provider']
  cfg['review_model']='opus'
  with patch.object(t,'invoke_reviewer',return_value=subprocess.CompletedProcess([],0,json.dumps({'structured_output':self.approval()}),'')) as run:
   t.review(self.d,self.repo,self.state,'plan')
   self.assertEqual(run.call_args[0][0][0],'claude')
 def test_incomplete_stream(self):
  with self.assertRaisesRegex(ValueError,'Incomplete'): t.codex_result('{"type":"turn.failed"}')
 def test_unapproved_plan_blocks_start(self):
  with self.assertRaisesRegex(ValueError,'approved'): t.start(self.d,self.repo,self.state)
 def test_plan_modification_invalidates_approval(self):
  self.approve_plan();(self.d/'plan.md').write_text('different plan')
  with self.assertRaisesRegex(ValueError,'changed'): t.start(self.d,self.repo,self.state)
 def test_protected_branch_and_dirty_tree_block_start(self):
  self.approve_plan();t.git(self.repo,'branch','-m','staging')
  with self.assertRaisesRegex(ValueError,'feature branch'): t.start(self.d,self.repo,self.state)
  t.git(self.repo,'branch','-m','feat/smoke');(self.repo/'app.txt').write_text('dirty')
  with self.assertRaisesRegex(ValueError,'clean'): t.start(self.d,self.repo,self.state)
 def test_missing_gate_script_blocks_start(self):
  self.approve_plan();(self.repo/'.codex-team/gates.sh').unlink()
  with self.assertRaisesRegex(ValueError,'No gates'): t.start(self.d,self.repo,self.state)
 def test_missing_and_stale_gate_results_block_review(self):
  self.begin()
  with self.assertRaisesRegex(ValueError,'Missing gates'): t.review(self.d,self.repo,self.state,'code')
  t.gates(self.d,self.repo,self.state);(self.repo/'app.txt').write_text('hello')
  with self.assertRaisesRegex(ValueError,'Stale gates'): t.review(self.d,self.repo,self.state,'code')
 def test_failed_gate_downgrades_model_approval(self):
  self.begin();(self.repo/'.codex-team/gates.sh').write_text('exit 1\n');t.gates(self.d,self.repo,self.state)
  with self.fake(): result=t.review(self.d,self.repo,self.state,'code')
  self.assertEqual(result['verdict'],'CHANGES_REQUESTED')
  self.assertIn('R1-G1',(self.d/'tasks.md').read_text())
  t.rebuild_reports(self.d);self.assertEqual((self.d/'tasks.md').read_text().count('R1-G1'),1)
 def test_changed_source_during_checks_is_failure(self):
  self.begin();(self.repo/'.codex-team/gates.sh').write_text('echo changed >> app.txt\n')
  self.assertFalse(t.gates(self.d,self.repo,self.state)['passed'])
 def test_untracked_changes_invalidate_approval(self):
  self.begin();t.gates(self.d,self.repo,self.state)
  with self.fake(): t.review(self.d,self.repo,self.state,'code')
  self.assertEqual(t.final(self.d,self.repo,self.state)['status'],'APPROVED')
  (self.repo/'new.txt').write_text('new')
  self.assertEqual(t.final(self.d,self.repo,self.state)['status'],'INCOMPLETE')
 def test_review_errors_do_not_consume_budget(self):
  with patch.object(t,'invoke_reviewer',return_value=subprocess.CompletedProcess([],1,'','failure')):
   with self.assertRaisesRegex(ValueError,'codex failed'):t.review(self.d,self.repo,self.state,'plan')
  self.assertEqual(t.reviews(self.d,'plan'),[])
 def test_budget_enforced(self):
  self.state['config']['max_plan_reviews']=1
  data=self.approval();data['verdict']='CHANGES_REQUESTED'
  with self.fake(data):t.review(self.d,self.repo,self.state,'plan')
  with self.assertRaisesRegex(ValueError,'exhausted'):t.review(self.d,self.repo,self.state,'plan')
 def test_prior_blockers_require_explicit_followup(self):
  old=[{'findings':[{'id':'R1-01','severity':'major'}]}]
  with self.assertRaisesRegex(ValueError,'omitted'):t.normalize(self.approval(),old,'code',2)
 def test_checkbox_changes_preserve_plan_approval(self):
  self.approve_plan();(self.d/'tasks.md').write_text('- [x] T001 Append hello\n')
  t.ensure_plan(self.d,self.state)
 def test_branch_change_during_resume_is_rejected(self):
  self.begin();t.git(self.repo,'branch','-m','feat/different')
  with self.assertRaisesRegex(ValueError,'Branch changed'):t.start(self.d,self.repo,self.state)

if __name__=='__main__':unittest.main(verbosity=2)
