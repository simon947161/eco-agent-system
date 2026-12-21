"""Bounded real-process crash/restart tests of the new disposable model only.
python simulate_recovery.py --pr220-index PATH
No PR220 tests are rerun; no hardware/network outage is injected.
"""
import argparse,datetime as dt,hashlib,json,os,re,sqlite3,subprocess,sys,tempfile,time
from pathlib import Path
sys.dont_write_bytecode=True
from durable_model import apply,backup,canonical,connect,enqueue,recover,sha,state
HERE=Path(__file__).resolve().parent
EXPECTED_INDEX='caa097df27c6f9c036b1b89bd1df42fc956d3628b1da45f44f17f2b3e20508a4'
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--pr220-index',type=Path,required=True);args=parser.parse_args()
    started=dt.datetime.now(dt.timezone.utc);timer=time.perf_counter();records=[];proofs=[]
    def check(name,ok,scope='new durable offline model'):
        records.append({'name':name,'status':'PASS' if ok else 'FAIL','scope':scope})
        assert ok,name
    raw=args.pr220_index.read_bytes();check('PR220 artifact SHA256 matches fixed build',hashlib.sha256(raw).hexdigest()==EXPECTED_INDEX,'reuse identity only, not suite rerun')
    bundle=json.loads(re.search(r'<script id="safe-bundle" type="application/json">(.*?)</script>',raw.decode(),re.S).group(1))
    payloads=[]
    for p in bundle['packets']:
        b=p['text'].encode();assert hashlib.sha256(b).hexdigest()==p['sha256']
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==p['blob']
        value=json.loads(p['text'])
        payloads.append({'consumer_schema':1,'mode':'read_only_mirror','input':{k:p[k] for k in ['commit','blob','sha256']},'cutoff':value['history']['cutoff'],'batch':value,'view':{'flag':False,'cursor':12,'mapLayer':'rain','picked':'batlow'},'scope':'Disposable durable model; not PR220 browser controller integration'})
    payloads.sort(key=lambda p:p['cutoff']);old,new=payloads
    with tempfile.TemporaryDirectory(prefix='climateos219-',dir=HERE.parents[2]) as folder:
        temp=Path(folder).resolve()
        assert temp.is_relative_to(HERE.parents[2].resolve()) and temp.name.startswith('climateos219-'), 'TEMP_PATH_BOUNDARY'
        db=temp/'consumer.db';saved=temp/'backup.db'
        oldfile=temp/'old.json';newfile=temp/'new.json'
        oldfile.write_text(canonical(old),encoding='utf8');newfile.write_text(canonical(new),encoding='utf8')
        def child(mode,path=db,file=newfile,fault='none'):
            argv=[sys.executable,str(HERE/'durable_model.py'),mode,str(path)]
            if mode=='apply':argv += [str(file),sha(file.read_text(encoding='utf8')),fault]
            return subprocess.run(argv,capture_output=True,text=True,timeout=15)
        apply(db,old,sha(canonical(old)));before=sha(canonical(state(db)));r=child('read')
        check('Fresh process reads identical committed checkpoint',r.returncode==0 and sha(canonical(json.loads(r.stdout)))==before)
        key=new['input']['blob']+':1';enqueue(db,key,{'input':new['input'],'request':'refresh_read_only'})
        r=child('apply',fault='exit_before_commit');after=sha(canonical(state(db)))
        check('Abrupt process exit before commit preserves previous state',r.returncode==71 and before==after)
        conn=connect(db);queued=conn.execute('SELECT count(*) FROM queue').fetchone()[0];applied=conn.execute('SELECT count(*) FROM applied').fetchone()[0];conn.close()
        check('Uncommitted queue drain and applied marker roll back together',queued==1 and applied==1)
        proofs.append({'case':'process exit before commit','before_sha256':before,'after_sha256':after,'exit_code':71})
        backup(db,saved);r=child('apply',fault='exit_after_commit');fresh=child('read')
        check('Exit after commit before acknowledgement survives fresh process',r.returncode==72 and fresh.returncode==0 and json.loads(fresh.stdout)==new)
        r=child('apply');conn=connect(db);rows=conn.execute('SELECT count(*) FROM applied').fetchone()[0];queue=conn.execute('SELECT count(*) FROM queue').fetchone()[0];conn.close()
        check('Retry after lost acknowledgement has no duplicate effect',r.returncode==0 and r.stdout.strip()=='DUPLICATE_NO_EFFECT' and rows==2 and queue==0)
        check('Old already-applied request cannot replace current checkpoint',apply(db,old,sha(canonical(old)))=='DUPLICATE_NO_EFFECT' and state(db)==new)
        freshdb=temp/'fresh.db';apply(freshdb,new,sha(canonical(new)))
        try:apply(freshdb,old,sha(canonical(old)));refused=False
        except ValueError:refused=True
        check('Unseen regressing snapshot refused',refused and state(freshdb)==new)
        disk=temp/'disk.db';apply(disk,old,sha(canonical(old)))
        try:apply(disk,new,sha(canonical(new)),'disk_full_model');refused=False
        except sqlite3.OperationalError:refused=True
        check('Injected disk-full error preserves committed checkpoint',refused and state(disk)==old,'exception simulation, not actual disk exhaustion')
        try:apply(db,{**new,'cutoff':'2099-01-01'},sha(canonical(new)));refused=False
        except ValueError:refused=True
        check('Changed checkpoint with original trusted digest refused',refused and state(db)==new)
        for n in range(4):enqueue(db,'synthetic-local-request-'+str(n),{'input':new['input'],'request_variant':n})
        try:enqueue(db,'overflow',{'input':new['input']});refused=False
        except ValueError:refused=True
        conn=connect(db);queue=conn.execute('SELECT count(*) FROM queue').fetchone()[0];conn.close()
        check('Bounded offline queue persists and applies backpressure',refused and queue==4)
        conn=connect(db);conn.execute("UPDATE checkpoint SET body=body||' '");conn.close()
        restored=recover(db,saved);check('Corrupt checkpoint uses verified older backup with explicit status',restored['status']=='BACKUP_RECOVERY_STALE_REVALIDATION_REQUIRED' and restored['state']==old)
        proofs.append({'case':'backup recovery','expected_sha256':before,'recovered_sha256':sha(canonical(restored['state'])),'cutoff':restored['state']['cutoff'],'same_physical_disk_simulation':True})
        saved.write_bytes(b'corrupt disposable database')
        check('Primary and backup corruption fail closed',recover(db,saved)=={'status':'FAIL_CLOSED','state':None})
        concurrent=temp/'concurrent.db';apply(concurrent,old,sha(canonical(old)))
        argv=[sys.executable,str(HERE/'durable_model.py'),'apply',str(concurrent),str(newfile),sha(canonical(new)),'none']
        procs=[subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for _ in range(2)]
        output=[p.communicate(timeout=15) for p in procs]
        check('Concurrent local retries produce one commit and one duplicate',all(p.returncode==0 for p in procs) and sorted(x[0].strip() for x in output)==['COMMITTED','DUPLICATE_NO_EFFECT'] and state(concurrent)==new)
        actual_bytes=sum(p.stat().st_size for p in temp.iterdir() if p.is_file())
    check('Disposable directory removed',not temp.exists())
    check('Upstream artifact unchanged',hashlib.sha256(args.pr220_index.read_bytes()).hexdigest()==EXPECTED_INDEX,'reuse integrity only')
    receipt={'status':'PASS','started_utc':started.isoformat(),'elapsed_seconds':time.perf_counter()-timer,'checks':len(records),'records':records,'proofs':proofs,'temporary_bytes_before_cleanup':actual_bytes,'network_requests':0,'GPU_calls':0,'host_hardware_tests':0,'existing_suites_rerun':0,'input_pr220':'d99b035bdceb7a3daaba66c7885d71f04be50586','input_index_sha256':EXPECTED_INDEX,'limits':'Actual child-process termination/restart and SQLite recovery only. Not electrical power loss, storage-controller flush durability, independent backup media, real GPU01, browser UI or production acceptance.'}
    (HERE/'evidence/recovery_simulation.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in receipt.items() if k not in ['records','proofs']}))
if __name__=='__main__':main()
