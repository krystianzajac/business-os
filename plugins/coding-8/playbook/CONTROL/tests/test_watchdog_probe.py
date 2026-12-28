import importlib.util
import json
import os
import tempfile
import time
import unittest
from unittest import mock
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('wd',ROOT/'scripts/watchdog_probe.py')
wd=importlib.util.module_from_spec(s);s.loader.exec_module(wd)

class WatchdogProbeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'agent.log'
        self.path.write_text('alive')
        self.data={'schema_version':1,'agents':[{'name':'lead','pid':os.getpid(),'transcript':str(self.path),'max_idle_seconds':90}], 'watchers':[],'locks':[]}
    def test_live_process_recent_transcript(self):
        self.assertEqual(wd.probe(self.data)['status'],'WATCHDOG_CLEAR_LOCAL')
    def test_stale_transcript_detected_even_when_pid_is_running(self):
        old=time.time()-200
        os.utime(self.path,(old,old))
        self.assertEqual(wd.probe(self.data)['status'],'WATCHDOG_ALERT')
    def test_missing_process_detected(self):
        self.data['agents'][0]['pid']=98765432
        self.assertEqual(wd.probe(self.data)['status'],'WATCHDOG_ALERT')
    def test_missing_transcript_not_healthy(self):
        self.data['agents'][0]['transcript']=str(self.path.parent/'missing.log')
        self.assertEqual(wd.probe(self.data)['status'],'WATCHDOG_ALERT')
    def test_stale_lock_detected(self):
        lock=self.path.parent/'writer.lock';lock.write_text('held')
        old=time.time()-300;os.utime(lock,(old,old))
        self.data['locks']=[{'path':str(lock),'max_age_seconds':120}]
        self.assertEqual(wd.probe(self.data)['status'],'WATCHDOG_ALERT')
    def test_missing_agents_does_not_prove_health(self):
        self.data['agents']=[]
        self.assertEqual(wd.probe(self.data)['status'],'WATCHDOG_ALERT')
    def test_bad_schema_fails(self):
        with self.assertRaises(ValueError):wd.probe({'schema_version':1,'agents':[]})
    def test_disk_missing_is_alert(self):
        self.data['disk']={'path':'/definitely/missing/path','min_free_mb':12}
        self.assertEqual(wd.probe(self.data)['status'],'WATCHDOG_ALERT')

G=1024**3
class DiskTests(WatchdogProbeTests):
    def space(self, free, total=1000):
        return mock.patch.object(wd.shutil,'disk_usage',return_value=mock.Mock(free=int(free*G),total=int(total*G)))
    def check(self, free, now=1e6, total=1000, **disk):
        with self.space(free,total): return wd.disk_alerts(dict({'path':'/'},**disk),now)
    def state(self): return str(self.path.parent/'disk-state')
    def test_defaults_apply_when_nothing_is_named(self):
        st=self.state()
        for free,total,low in ((71,1000,False),(69,1000,True),(21,100,False),(19,100,True),(71,4000,False),(69,4000,True)):
            got=self.check(free,total=total,state_file=self.state()+str((free,total)))
            self.assertEqual(any('disk low' in a for a in got),low,(free,total))
    def test_naming_one_limit_does_not_bring_in_the_other(self):
        self.assertEqual(self.check(6,min_free_gb=5,state_file=self.state()),[])
        self.assertIn('disk low',self.check(4,min_free_gb=5,state_file=self.state())[0])
        self.assertEqual(self.check(60,min_free_share=.05,state_file=self.state()+'2'),[])
        self.assertIn('disk low',self.check(40,min_free_share=.05,state_file=self.state()+'3')[0])
    def test_floor_share_and_gb_the_stricter_wins(self):
        for free,gb,share,low in ((50,40,.01,False),(50,60,.01,True),(50,1,.04,False),(50,1,.06,True)):
            got=self.check(free,min_free_gb=gb,min_free_share=share,state_file=self.state())
            self.assertEqual(any('disk low' in a for a in got),low,(free,gb,share))
    def test_low_space_names_the_largest_monitored_folders_even_under_their_limits(self):
        big, small = self.path.parent/'big', self.path.parent/'small'
        big.mkdir(); small.mkdir()
        (big/'f').write_bytes(b'x'*3000000); (small/'f').write_bytes(b'x'*1000)
        folders=[{'path':str(small),'max_gb':50},{'path':str(big),'max_gb':50}]
        got=self.check(4,min_free_gb=5,state_file=self.state(),folders=folders)
        self.assertFalse(any('folder too large' in a for a in got))
        line=[a for a in got if a.startswith('largest monitored folders')]
        self.assertEqual(len(line),1,got)
        self.assertLess(line[0].index(str(big)),line[0].index(str(small)))
        got=self.check(60,min_free_gb=5,state_file=self.state()+'x',folders=folders)
        self.assertFalse(any('largest monitored' in a for a in got))
    def test_an_older_inventory_keeps_its_own_limit(self):
        self.assertEqual(self.check(3,min_free_mb=2048),[])
        self.assertIn('disk low',self.check(1,min_free_mb=2048)[0])
        self.assertIn('disk low',self.check(3,min_free_mb=2048,min_free_gb=5)[0])
    def test_growth_per_hour(self):
        st=self.state()
        self.assertEqual(self.check(500,now=1e6,state_file=st),[])
        self.assertEqual(self.check(495,now=1e6+600,state_file=st),[])
        self.assertIn('disk filling: 15.0',self.check(485,now=1e6+1200,state_file=st)[0])
        self.assertIn('disk filling',self.check(470,now=1e6+3600,state_file=st)[0])
    def test_slow_growth_and_old_readings_are_quiet(self):
        st=self.state()
        for i in range(30): self.assertEqual(self.check(500-9*i/6,now=1e6+600*i,state_file=st),[],i)
        self.assertEqual(self.check(300,now=1e6+86400,state_file=st),['disk growth unknown: no reading in the last 75 minutes'])
        self.assertEqual(self.check(300,now=1e6+86460,state_file=st),[])
        self.assertLess(len(json.loads(Path(st).read_text())['watchdog_disk']),20)
    def test_clock_set_back_is_not_growth(self):
        st=self.state(); self.check(500,now=1e6,state_file=st)
        self.assertEqual(self.check(400,now=1e6-5000,state_file=st),['disk growth unknown: no reading in the last 75 minutes'])
    def test_exactly_at_the_growth_limit_is_not_over_it(self):
        for lost,want in ((10,0),(10.001,1)):
            st=self.state()+str(lost); self.check(500,now=1e6,state_file=st)
            self.assertEqual(len(self.check(500-lost,now=1e6+3600,state_file=st)),want,lost)
    def test_readings_far_apart_are_unknown(self):
        for gap,want in ((4499,'filling'),(4501,'unknown: no reading')):
            st=self.state()+str(gap); self.check(200,now=1e6,state_file=st)
            got=self.check(150,now=1e6+gap,state_file=st,min_free_gb=1)
            self.assertEqual(len(got),1);self.assertIn(want,got[0])
    def test_half_written_state_starts_again(self):
        st=Path(self.state());self.check(500,state_file=str(st));whole=st.read_text()
        for n in range(len('{"watchdog_disk": ['),len(whole)):
            st.write_text(whole[:n])
            self.assertIn('damaged',self.check(500,state_file=str(st))[0],n)
            self.assertEqual(self.check(500,now=1e6+60,state_file=str(st)),[])
    def test_a_write_that_fails_leaves_the_old_state(self):
        st=Path(self.state());self.check(500,state_file=str(st));whole=st.read_text()
        with mock.patch.object(wd.os,'rename',side_effect=OSError(28,'full')): self.assertIn('not kept',self.check(500,now=1e6+60,state_file=str(st))[0])
        self.assertEqual(st.read_text(),whole);self.assertEqual([p.name for p in st.parent.iterdir() if 'new' in p.name],[])
    def test_growth_not_watched_is_said(self):
        self.assertIn('not watched',self.check(500)[0])
    def test_state_file_never_overwrites_something_else(self):
        for i,text in enumerate(('precious','{}','[]','{"watchdog_disk":[["a",1]]}','{"watchdog_disk":[[1,-1]]}')):
            p=self.path.parent/f'other{i}';p.write_text(text)
            self.assertIn('growth unknown',self.check(500,state_file=str(p))[0]);self.assertEqual(p.read_text(),text)
        real=self.path.parent/'real';real.write_text('');alone=self.path.parent/'alone';alone.write_text('');link=self.path.parent/'link';link.symlink_to(alone)
        hard=self.path.parent/'hard';os.link(real,hard);fifo=self.path.parent/'fifo';os.mkfifo(fifo)
        for p in (link,hard,fifo,self.path.parent,self.path.parent/'no'/'dir'):
            self.assertIn('growth unknown',self.check(500,state_file=str(p))[0],p)
        self.assertEqual(real.read_text(),'')
    def test_folder_sizes(self):
        d=self.path.parent/'temp';(d/'sub').mkdir(parents=True);(d/'sub'/'f').write_bytes(b'x'*3_000_000);os.link(d/'sub'/'f',d/'hard')
        out=self.path.parent/'outside';out.mkdir();(out/'big').write_bytes(b'x'*9_000_000);(d/'link').symlink_to(out)
        one=lambda gb,p=d:self.check(500,state_file=self.state(),folders=[{'path':str(p),'max_gb':gb}])
        self.assertIn('folder too large',one(0.002)[0]); self.assertEqual(one(0.004),[])
        self.assertEqual(one(0,self.path.parent/'absent'),[])
        for p in (self.path,d/'link'): self.assertIn('size unknown',one(9,p)[0],p)
    def test_a_folder_too_large_to_measure_is_an_alert(self):
        d=self.path.parent/'temp';d.mkdir();(d/'f').touch()
        with mock.patch.object(wd,'tree_bytes',side_effect=lambda p:wd.__dict__['_real'](p,-1)):
            wd._real=self.real; self.assertIn('size unknown',self.check(500,state_file=self.state(),folders=[{'path':str(d),'max_gb':9}])[0])
    real=staticmethod(wd.tree_bytes)
    def test_bad_policies_are_refused(self):
        for bad in ({'min_free_gb':-1},{'min_free_gb':'20'},{'min_free_gb':True},{'min_free_share':1},{'min_free_share':float('nan')},{'max_growth_gb_per_hour':None},{'min_free_mb':1.5},{'state_file':'relative'},{'state_file':1},{'folders':{}},{'folders':[{'path':'rel','max_gb':1}]},{'folders':[{'path':'/x'}]},{'path':1}):
            with self.assertRaises(ValueError,msg=bad): self.check(500,**bad)
    def test_descriptive_metadata_goes_on_as_in_610(self):
        self.assertEqual(self.check(500,min_free_mb=1,description='build volume',owner={'team':'x'}),[])
        data={'schema_version':1,'agents':[],'watchers':[],'locks':[],'disk':{'path':'.','min_free_mb':1,'description':'build volume'}}
        self.assertEqual(wd.probe(data)['alerts'],['No registered agents: liveness unverified'])
    def test_misspelt_keys_are_an_error(self):
        for key in ('min_fre_gb','min_free_g','folder','Folders','state_files','statefile','max_growth_gb_hour','min_free_shares','paths'):
            for old in ({},{'min_free_mb':1}):
                with self.assertRaises(ValueError,msg=key): self.check(500,**dict(old,**{key:1}))
        with self.assertRaises(ValueError): self.check(500,description='build volume')
        for key in wd.DISK_NOTES:
            self.assertEqual(self.check(500,min_free_mb=1,**{key:'x'}),[],key)
            with self.assertRaises(ValueError,msg=key): self.check(500,**{key:'x'})
        for key in ('description','owner','comment','note','volume','team','purpose','label','runbook','url'):
            self.assertEqual(self.check(500,min_free_mb=1,**{key:'x'}),[],key)
    def test_probe_reports_the_disk(self):
        self.data['disk']={'path':'/','state_file':self.state()}
        with self.space(1): self.assertEqual(wd.probe(self.data)['status'],'WATCHDOG_ALERT')
        with self.space(500): self.assertIn('transcript stale',wd.probe(self.data,now=time.time()+90000)['alerts'][0])

PS=[(9*G,41,'indexer'),(2*G,7,'browser'),(G//2,3,'shell')]
class MemoryTests(unittest.TestCase):
    """Every reading of the system is replaced here; the parsers get sample text."""
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup); self.state=str(Path(self.temp.name)/'state')
    def run_check(self, swap, procs=PS, **limits):
        notes=[]
        readings=(mock.patch.object(wd,'read_swap',side_effect=swap) if isinstance(swap,BaseException) else mock.patch.object(wd,'read_swap',return_value=swap),
                  mock.patch.object(wd,'read_processes',return_value=procs), mock.patch.object(wd,'read_ram',return_value=64*G), mock.patch.object(wd.shutil,'disk_usage',return_value=mock.Mock(free=500*G,total=1000*G)))
        with readings[0],readings[1],readings[2],readings[3]:
            return wd.disk_alerts(dict({'path':'/','state_file':self.state},**limits),1e6,notes),notes
    def test_large_swap_warns_while_the_disk_is_still_above_its_floor(self):
        alerts,notes=self.run_check(30*G,swap_warn_gb=8)
        self.assertTrue(any(a.startswith('swap high: 30.0 GB') for a in alerts)); self.assertFalse(any('disk low' in a for a in alerts))
        self.assertIn('swap in use: 30.0 GB',notes); self.assertIn('indexer (pid 41): 9.0 GB',notes[1])
    def test_small_swap_is_printed_and_does_not_warn(self):
        alerts,notes=self.run_check(G,swap_warn_gb=8)
        self.assertEqual([a for a in alerts if 'swap' in a],[]); self.assertEqual(notes[0],'swap in use: 1.0 GB')
    def test_a_swap_that_cannot_be_read_is_not_checked_and_never_fine(self):
        alerts,notes=self.run_check(OSError('no access'),swap_warn_gb=8)
        self.assertTrue(any(a.startswith('swap not checked') for a in alerts)); self.assertFalse(any('swap in use' in n for n in notes))
    def test_a_process_over_its_limit_is_named(self):
        alerts,_=self.run_check(0,process_warn_gb=8)
        self.assertEqual([a for a in alerts if a.startswith('process above')],['process above 8 GB: indexer (pid 41): 9.0 GB'])
    def test_nothing_is_read_unless_the_policy_names_a_limit(self):
        with mock.patch.object(wd,'read_swap',side_effect=AssertionError),mock.patch.object(wd,'read_processes',side_effect=AssertionError),\
             mock.patch.object(wd.shutil,'disk_usage',return_value=mock.Mock(free=500*G,total=1000*G)):
            self.assertEqual(wd.disk_alerts({'path':'/','state_file':self.state},1e6),[])
        with self.assertRaises(ValueError): self.run_check(0,swap_warn_gb='big')
    def test_only_the_five_largest_processes_are_printed_and_a_missing_list_is_not_checked(self):
        many=[(i*G//10,i,f'p{i}') for i in range(1,9)]
        _,notes=self.run_check(0,many,swap_warn_gb=8); self.assertTrue(notes[1].startswith('largest processes: p8 (pid 8)')); self.assertNotIn('p3 ',notes[1])
        with mock.patch.object(wd,'read_swap',return_value=0),mock.patch.object(wd,'read_processes',side_effect=OSError('no ps')),\
             mock.patch.object(wd.shutil,'disk_usage',side_effect=OSError('gone')):
            alerts=wd.disk_alerts({'path':'/','state_file':self.state,'swap_warn_gb':8},1e6,[])
        self.assertTrue(any(a.startswith('processes not checked') for a in alerts)); self.assertTrue(any(a.startswith('disk unreadable') for a in alerts))
    def test_sample_text_of_both_systems(self):
        self.assertEqual(wd.swap_used('total = 4096.00M  used = 1536.00M  free = 2560.00M  (encrypted)',True),1.5*G)
        self.assertEqual(wd.swap_used('MemTotal: 1 kB\nSwapTotal:  4194304 kB\nSwapFree:   2097152 kB\n',False),2*G)
        with self.assertRaises(KeyError): wd.swap_used('SwapTotal: 4 kB\n',False)
    def test_impossible_swap_figures_are_not_a_reading(self):
        for text,mac in (('SwapTotal: 100 kB\nSwapFree: 200 kB\n',False),('total = 1.00M  used = 2.00M  free = 0.00M',True)):
            with self.assertRaises(ValueError): wd.swap_used(text,mac)
    def test_the_free_figure_of_macos_must_agree_with_the_other_two(self):
        line='total = 8192.00M  used = 1024.00M  free = %s  (encrypted)'
        for free,ok in (('7168.00M',True),('12288.00M',False),('-1024.00M',False),('100.00M',False)):
            swap=wd.swap_used(line%free,True) if ok else None
            if not ok:
                with self.assertRaises(ValueError) as caught: wd.swap_used(line%free,True)
                swap=caught.exception
            alerts,notes=self.run_check(swap,swap_warn_gb=2)
            self.assertEqual(any(a.startswith('swap not checked') for a in alerts),not ok,free); self.assertEqual('swap in use: 1.0 GB' in notes,ok,free)
        with self.assertRaises(AttributeError): wd.swap_used('total = 8192.00M  used = 1024.00M',True)
    def test_an_empty_or_impossible_process_list_is_not_checked_and_raises_the_alert(self):
        for rows in ([],[(-1,5,'x')],[(G,0,'x')],[(65*G,5,'x')]):
            alerts,notes=self.run_check(0,rows,swap_warn_gb=8)
            self.assertTrue(any(a.startswith('processes not checked') for a in alerts),rows); self.assertEqual(len(notes),1,rows)

if __name__=='__main__':unittest.main()
