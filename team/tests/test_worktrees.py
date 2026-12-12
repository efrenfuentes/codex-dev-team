import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from test_team import t, p

ROOT = p.parents[1]


class Worktrees(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='team integration ')
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name).resolve()
        subprocess.run(['git','init','-q','-b','main',str(self.repo)],check=True)
        self.git('config','user.name','Test')
        self.git('config','user.email','test@example.invalid')
        self.git('config','commit.gpgsign','false')
        (self.repo/'app').write_text('baseline')
        self.git('add','app')
        self.git('commit','-qm','fixture')

    def git(self,*args):
        return t.textgit(self.repo,*args)

    def cli(self,*args,fail=False,cwd=None):
        r = subprocess.run(['python3','-B',str(p),*args],cwd=cwd or self.repo,capture_output=True,text=True)
        self.assertEqual(r.returncode, int(fail),r.stdout+r.stderr)
        return json.loads(r.stdout)

    def feature(self,kind='init'):
        out = self.cli(kind,'example')
        self.d = Path(out['feature_dir'])
        self.w = Path(out['repo'])
        self.state = t.read(self.d/'state.json')
        return out

    def test_isolated_fix_and_status(self):
        (self.repo/'app').write_text('local work')
        self.assertEqual(self.feature('fix')['branch'],'fix/001-example')
        self.assertEqual((self.w/'app').read_text(),'baseline')
        self.assertEqual(self.git('status','--porcelain'),'M app')
        self.assertEqual(self.cli('init','example',cwd=self.w)['branch'],'feat/002-example')
        self.assertEqual(len(self.cli('status')),2)
        self.assertEqual(self.cli('status','1',cwd=self.w)['phase'],'planning')
        self.assertFalse((self.d/'.lock').exists())
        self.cli('init','bad','--base','missing',fail=True)

    def test_clean_preserves_evidence_branch_and_local_files(self):
        self.feature()
        self.assertFalse(self.cli('clean','001')['applied'])
        self.cli('clean','001','--apply',cwd=self.w,fail=True)
        self.git('config','core.excludesFile',str(self.repo/'ignore'))
        (self.repo/'ignore').write_text('secrets\n')
        (self.w/'secrets').write_text('local')
        self.cli('clean','1','--apply',fail=True)
        (self.w/'secrets').unlink()
        (self.w/'app').write_text('dirty')
        self.cli('clean','1','--apply',fail=True)
        (self.w/'app').write_text('baseline')
        self.assertTrue(self.cli('clean','1','--apply')['applied'])
        self.assertFalse(self.w.exists())
        self.assertTrue(self.git('rev-parse','feat/001-example'))
        self.assertEqual(self.cli('status','001')['phase'],'cleaned')
        self.cli('clean','1','--apply',fail=True)

    def test_fast_forward(self):
        self.feature()
        (self.repo/'app').write_text('upstream')
        self.git('commit','-qam','advance')
        self.assertFalse(self.cli('sync','1')['applied'])
        self.assertEqual((self.w/'app').read_text(),'baseline')
        (self.w/'app').write_text('pending')
        self.cli('sync','1','--apply',fail=True)
        (self.w/'app').write_text('baseline')
        self.assertTrue(self.cli('sync','1','--apply')['applied'])
        self.assertEqual((self.w/'app').read_text(),'upstream')
        self.assertEqual(self.cli('sync','1')['status'],'current')

    def test_full_cycle_shared_gate(self):
        self.feature()
        for name in ('plan','tasks','spec'):
            (self.d/(name+'.md')).write_text('- [ ] T001 Test')
        (self.d.parent/'gates.sh').write_text('test "$(cat app)" = changed\n')
        msg = dict(verdict='APPROVED',summary='ok',findings=[],previous_findings=[])
        events = [dict(type='item.completed',item=dict(type='agent_message',text=json.dumps(msg))),dict(type='turn.completed')]
        with patch.object(t,'invoke_reviewer',return_value=subprocess.CompletedProcess([],0,'\n'.join(map(json.dumps,events)),'')):
            t.review(self.d,self.w,self.state,'plan')
            self.assertEqual(self.cli('start','1')['repo'],str(self.w))
            (self.w/'app').write_text('changed')
            self.assertTrue(self.cli('gates','1')['passed'])
            t.review(self.d,self.w,t.read(self.d/'state.json'),'code')
        self.assertEqual(self.cli('final','1')['status'],'APPROVED')
        self.assertEqual(self.cli('status','1')['phase'],'approved')
        (self.w/'app').write_text('changed again')
        self.assertEqual(self.cli('status','1')['phase'],'stale')
        self.assertEqual((self.repo/'app').read_text(),'baseline')

    def test_install_restore(self):
        home = self.repo/'codex home'
        (home/'team').mkdir(parents=True)
        (home/'team/old').write_text('original')
        def install(*args):
            subprocess.run([str(ROOT/'install.sh'),*args],env=dict(os.environ,CODEX_HOME=str(home)),check=True,capture_output=True)
        install('--dry-run')
        self.assertFalse((home/'team').is_symlink())
        install()
        install()
        self.assertEqual(len(list((home/'skills').glob('team-*'))),7)
        self.assertEqual((home/'team').resolve(),ROOT/'team')
        install('--uninstall')
        self.assertEqual((home/'team/old').read_text(),'original')
        self.assertFalse((home/'skills/team-fix').is_symlink())

    def test_doctor(self):
        with patch.object(t.shutil,'which',return_value=None):
            result = t.doctor(self.repo)
        self.assertFalse(result['ready'])
        self.assertEqual(self.git('status','--porcelain'),'')
