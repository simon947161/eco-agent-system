"""New integration behavior tests only. No baseline suites or live outage injection."""
import argparse,copy,datetime as dt,hashlib,json,sqlite3,subprocess,sys,tempfile,time
from pathlib import Path
sys.dont_write_bytecode=True
import durable_adapter as A
HERE=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--pr220',required=True);parser.add_argument('--pr221',required=True);parser.add_argument('--node',required=True);args=parser.parse_args()
    start=dt.datetime.now(dt.timezone.utc);timer=time.perf_counter();records=[];proofs=[];commands=[];peak_files=0;failure=None
    bridge=A.Bridge(args.pr220,args.pr221,args.node);pins=json.loads((HERE/'baseline_pins.json').read_text());roots={'220':Path(args.pr220),'221':Path(args.pr221)}
    def identities():
        out={}
        for pr,pin in pins.items():
            for f in pin['files']:
                data=(roots[pr]/f['path']).read_bytes();value=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest();assert value==f['git_blob'],f['path'];out[pr+'/'+f['path']]=value
        return out
    before=identities()
    def check(name,ok,scope='new integration'):
        records.append({'name':name,'status':'PASS' if ok else 'FAIL','scope':scope})
        if not ok:raise AssertionError(name)
    with tempfile.TemporaryDirectory(prefix='resilience-p1-',dir=A.CHECKOUT) as temporary:
        root=Path(temporary).resolve();assert root.parent==A.CHECKOUT and root.name.startswith('resilience-p1-')
        (root/'.resilience-p1-disposable').write_text('offline-test-only')
        def argv(db):return [sys.executable,str(HERE/'durable_adapter.py'),'--pr220',args.pr220,'--pr221',args.pr221,'--node',args.node,'--root',str(root),'--db',db]
        def run(db,cmd,exit_code=0):
            p=subprocess.run(argv(db),input=json.dumps(cmd),text=True,encoding='utf8',capture_output=True,timeout=30)
            commands.append({'db':db,'operation':cmd['op'],'fault':cmd.get('fault','none'),'exit_code':p.returncode})
            assert p.returncode==exit_code,(cmd['op'],p.returncode,p.stdout,p.stderr)
            return json.loads(p.stdout) if p.stdout.strip() else None
        def initialize(db):run(db,{'op':'init'})
        def queue(db,rid,e):return run(db,{'op':'enqueue','request_id':rid,'envelope':e})
        def apply(db,q,fault='none',exit_code=0):return run(db,{'op':'replay','key':q['key'],'fault':fault},exit_code)
        def read(db,**opts):return run(db,{'op':'read',**opts})
        def metrics(db):
            c=sqlite3.connect(root/db)
            try:return {'queue':c.execute('SELECT count(*) FROM queue').fetchone()[0],'applied':c.execute('SELECT count(*) FROM applied').fetchone()[0],'pending':c.execute("SELECT count(*) FROM requests WHERE status='PENDING'").fetchone()[0]}
            finally:c.close()
        def seed(db,e,rid='seed'):
            initialize(db);q=queue(db,rid,e);apply(db,q);return q
        def edit(db,sql,values=()):
            c=sqlite3.connect(root/db)
            try:c.execute(sql,values);c.commit()
            finally:c.close()
        def hashfile(db):return hashlib.sha256((root/db).read_bytes()).hexdigest()
        def race(db,requests):
            processes=[]
            try:
                processes=[subprocess.Popen(argv(db),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf8') for _ in requests]
                for process,request in zip(processes,requests):
                    process.stdin.write(json.dumps({'op':'replay','key':request['key']}));process.stdin.close();process.stdin=None
                outputs=[process.communicate(timeout=30) for process in processes]
                codes=[process.returncode for process in processes];statuses=[json.loads(x[0])['status'] for x in outputs]
                commands.append({'db':db,'operation':'two concurrent replay processes','exit_codes':codes,'statuses':statuses})
                return codes,statuses
            finally:
                for process in processes:
                    if process.poll() is None:process.kill();process.wait(timeout=5)
        try:
            old=run('consumer.db',{'op':'capture','snapshot':'previous'})
            current=run('consumer.db',{'op':'capture','snapshot':'current'})
            on=run('consumer.db',{'op':'capture','snapshot':'current','view':{'flag':True,'cursor':12,'mapLayer':'rain','picked':'batlow','attempts':3,'query':{'lag':3,'temperature':18}}})
            eold,ecur,eon=[x['envelope'] for x in [old,current,on]]
            check('Actual PR220 admission and default OFF avoids exploration engine',current['stats']['raw_arrays']==32 and current['stats']['engine_loads']==0 and json.loads(ecur['state_json'])['flag'] is False)
            check('Enabled query uses original PR220 controller and embedded exploration engine',on['stats']['engine_loads']==1 and on['stats']['exploration_queries']==1 and json.loads(eon['state_json'])['attempts']==3)
            seed('consumer.db',eold)
            first=read('consumer.db');check('Fresh Python and Node processes restore exact OFF producer bytes',first['state_json']==eold['state_json'] and first['state_sha256']==eold['state_sha256'])
            q=queue('consumer.db','enable',eon);apply('consumer.db',q);restored=read('consumer.db')
            check('ON query cursor labels provenance cache and result survive process restart',restored['state_json']==eon['state_json'] and restored['state']['panelResult']==json.loads(eon['state_json'])['panelResult'])
            proofs.append({'case':'ON restart','expected':eon['state_sha256'],'restored':restored['state_sha256'],'exact_state_json_equal':restored['state_json']==eon['state_json']})
            duplicate=queue('consumer.db','enable',eon)
            check('Repeated request identity has no queue or marker growth',duplicate['status']=='DUPLICATE_REQUEST' and metrics('consumer.db')=={'queue':0,'applied':2,'pending':0})
            conflict=run('consumer.db',{'op':'enqueue','request_id':'enable','envelope':ecur},2)
            check('Same request ID with different valid view is refused',conflict['reason']=='REQUEST_ID_CONFLICT' and read('consumer.db')['state_sha256']==eon['state_sha256'])
            q=queue('consumer.db','switch-off',ecur);before_hash=read('consumer.db')['state_sha256'];apply('consumer.db',q,'exit_before_commit',71);after=read('consumer.db')
            check('Actual exit before COMMIT restores previous state and retains pending queue atomically',after['state_sha256']==before_hash and metrics('consumer.db')=={'queue':1,'applied':2,'pending':1})
            proofs.append({'case':'before commit exit71','before':before_hash,'after':after['state_sha256'],'queue':1,'applied':2})
            apply('consumer.db',q,'exit_after_commit',72);after=read('consumer.db')
            check('Actual exit after COMMIT before ACK preserves new state and drains queue',after['state_json']==ecur['state_json'] and metrics('consumer.db')=={'queue':0,'applied':3,'pending':0})
            replay=apply('consumer.db',q)
            check('Lost ACK retry produces no duplicate effect',replay['status']=='DUPLICATE_NO_EFFECT' and metrics('consumer.db')['applied']==3)
            proofs.append({'case':'after commit exit72 and lost ACK retry','expected':ecur['state_sha256'],'restored':after['state_sha256'],'applied':3})
            q=queue('consumer.db','disk-error-on',eon);m=metrics('consumer.db');h=read('consumer.db')['state_sha256'];err=apply('consumer.db',q,'disk_full_exception',2)
            check('Disk-full exception preserves complete prior transaction',err['reason']=='SIMULATED_DISK_FULL' and metrics('consumer.db')==m and read('consumer.db')['state_sha256']==h,'exception injection, no real disk exhaustion')
            apply('consumer.db',q);check('Retry after storage exception commits once',read('consumer.db')['state_sha256']==eon['state_sha256'] and metrics('consumer.db')['applied']==4)
            h=hashfile('consumer.db')
            for fault in ['prepare','switch']:
                result=run('consumer.db',{'op':'capture','snapshot':'current','fault':fault},2)
                check('PR220 '+fault+' failure cannot reach durable commit',result['status']=='REFUSED' and hashfile('consumer.db')==h,'original controller with non-browser memory renderer')
            # Forged digests are recomputed deliberately; strict reconstruction must still reject.
            bad=copy.deepcopy(eon);value=json.loads(bad['state_json']);value['labels']['cutoff']='2099-01-01';bad['state_json']=json.dumps(value,ensure_ascii=False,separators=(',',':'));bad['state_sha256']=hashlib.sha256(bad['state_json'].encode()).hexdigest()
            reject=run('consumer.db',{'op':'enqueue','request_id':'bad-label','envelope':bad},2)
            check('Rehashed forged derived state rejected by reconstruction',reject['reason']=='RECONSTRUCTED_STATE_MISMATCH' and hashfile('consumer.db')==h)
            for field,change,reason in [('schema','v999','ENVELOPE_VERSION'),('dependencies',{**eon['dependencies'],'pr220':'0'*40},'DEPENDENCY_IDENTITY'),('provenance',{**eon['provenance'],'sha256':'0'*64},'UNAPPROVED_IDENTITY')]:
                bad=copy.deepcopy(eon);bad[field]=change;r=run('consumer.db',{'op':'enqueue','request_id':'bad-'+field,'envelope':bad},2)
                check('Admission refuses incompatible '+field,r['reason']==reason and hashfile('consumer.db')==h)
            initialize('bounded.db')
            for i in range(4):queue('bounded.db','q'+str(i),ecur)
            r=run('bounded.db',{'op':'enqueue','request_id':'overflow','envelope':ecur},2)
            check('Four-request bound applies persistent backpressure',r['reason']=='QUEUE_BACKPRESSURE' and metrics('bounded.db')['queue']==4)
            r=queue('bounded.db','q0',ecur);check('Duplicate enqueue at capacity remains idempotent',r['status']=='DUPLICATE_REQUEST' and metrics('bounded.db')['queue']==4)
            huge=copy.deepcopy(ecur);huge['state_json']+=' '*300000
            r=run('bounded.db',{'op':'enqueue','request_id':'huge','envelope':huge},2)
            check('Oversized envelope refused before storage',r['reason']=='QUEUE_ITEM_BUDGET' and metrics('bounded.db')['queue']==4)
            initialize('byte-limit.db');s=A.Store(root,'byte-limit.db',bridge);original_limit=A.MAX_QUEUE_BYTES;A.MAX_QUEUE_BYTES=len(bridge.model.canonical(ecur).encode())
            try:
                s.enqueue('one',ecur)
                try:s.enqueue('two',ecur);refused=False
                except A.Refused as ex:refused=str(ex)=='QUEUE_BACKPRESSURE'
                check('Byte-bound backpressure with reduced synthetic test budget',refused and metrics('byte-limit.db')['queue']==1,'test-only reduced byte limit, production constant unchanged')
            finally:A.MAX_QUEUE_BYTES=original_limit
            initialize('concurrent.db');q=queue('concurrent.db','same-request',ecur);codes,states=race('concurrent.db',[q,q])
            check('Two real concurrent consumers commit one request once',codes==[0,0] and sorted(states)==['COMMITTED','DUPLICATE_NO_EFFECT'] and metrics('concurrent.db')=={'queue':0,'applied':1,'pending':0})
            initialize('pending-order.db');qa=queue('pending-order.db','earlier',eold);qb=queue('pending-order.db','later',ecur);r=apply('pending-order.db',qa)
            check('Newer accepted intent supersedes earlier request before any commit',r['status']=='SUPERSEDED' and read('pending-order.db')['status']=='EMPTY')
            apply('pending-order.db',qb)
            initialize('order.db');older=queue('order.db','earlier',eold);newer=queue('order.db','later',ecur);apply('order.db',newer);r=apply('order.db',older)
            check('Late older queued request cannot replace newer committed state',r['status']=='SUPERSEDED' and read('order.db')['state_sha256']==ecur['state_sha256'] and metrics('order.db')=={'queue':0,'applied':1,'pending':0})
            stale=queue('order.db','new-intent-old-source',eold);r=apply('order.db',stale)
            check('Higher sequence cannot promote a regressing source snapshot',r['status']=='REGRESSING_SNAPSHOT' and read('order.db')['state_sha256']==ecur['state_sha256'])
            # Concurrent different-view requests: latest accepted sequence must win regardless of scheduling.
            initialize('two-views.db');qa=queue('two-views.db','off',ecur);qb=queue('two-views.db','on',eon)
            codes,states=race('two-views.db',[qa,qb])
            check('Concurrent distinct valid views settle on latest accepted sequence',codes==[0,0] and states==['SUPERSEDED','COMMITTED'] and read('two-views.db')['state_sha256']==eon['state_sha256'] and metrics('two-views.db')['queue']==0)
            for when,status in [('2026-12-20T00:00:00+00:00','RESTORED_STALE'),('2020-01-01T00:00:00+00:00','CLOCK_UNCERTAIN_STALE')]:
                r=read('consumer.db',now=when)
                check('Recovery clock yields '+status+' without rewriting data',r['status']==status and r['state_sha256']==eon['state_sha256'] and r['checked_at']==eon['checked_at'] and r['source_cutoff']==eon['cutoff'])
            run('consumer.db',{'op':'backup','other':'backup.db'});backup_hash=read('backup.db')['state_sha256']
            edit('consumer.db',"UPDATE checkpoint SET body=body||' '")
            r=run('consumer.db',{'op':'read'},2);check('Corrupt checkpoint fails closed on direct restore',r['reason']=='CHECKPOINT_HASH')
            h=hashfile('consumer.db');r=run('consumer.db',{'op':'recover','other':'backup.db'})
            check('Validated same-disk backup restores exact bytes with explicit stale label',r['status']=='BACKUP_RECOVERY_STALE' and r['state_sha256']==backup_hash and r['state_json']==eon['state_json'] and hashfile('consumer.db')==h,'same physical disk, no independent media claim')
            proofs.append({'case':'backup fallback','expected':eon['state_sha256'],'restored':r['state_sha256'],'same_disk':True,'primary_not_overwritten':True})
            (root/'backup.db').write_bytes(b'corrupt disposable database')
            r=run('consumer.db',{'op':'recover','other':'backup.db'});check('Two invalid copies return no state',r['status']=='FAIL_CLOSED' and r['state'] is None)
            seed('incompatible.db',ecur)
            c=sqlite3.connect(root/'incompatible.db');outer=json.loads(c.execute('SELECT body FROM checkpoint').fetchone()[0]);outer['envelope']['schema']='climateos.durable-consumer.v999';body=bridge.model.canonical(outer);c.execute('UPDATE checkpoint SET body=?,digest=?',(body,bridge.model.sha(body)));c.commit();c.close()
            r=run('incompatible.db',{'op':'read'},2);check('Restore rejects incompatible checkpoint even with recomputed storage hash',r['reason']=='ENVELOPE_VERSION')
            seed('ledger.db',ecur);edit('ledger.db','DELETE FROM applied');r=run('ledger.db',{'op':'read'},2);check('Partial applied ledger corruption cannot claim durable state',r['reason']=='APPLIED_LEDGER_MISMATCH')
            seed('queue-corrupt.db',ecur);q=queue('queue-corrupt.db','bad-queue',eon);edit('queue-corrupt.db',"UPDATE queue SET body=body||' '");r=apply('queue-corrupt.db',q,exit_code=2)
            check('Corrupt queue blocks replay and preserves committed state',r['reason']=='QUEUE_HASH' and read('queue-corrupt.db')['state_sha256']==ecur['state_sha256'])
            initialize('empty.db');initialize('empty-backup.db');r=run('empty.db',{'op':'recover','other':'empty-backup.db'});check('Empty stores are not verified recovery',r['status']=='FAIL_CLOSED' and r['state'] is None)
            initialize('version.db');edit('version.db','PRAGMA user_version=999');h=hashfile('version.db');r=run('version.db',{'op':'read'},2);check('Unsupported storage version refused without migration',r['reason']=='STORE_VERSION' and hashfile('version.db')==h)
            initialize('ledger-full.db');c=sqlite3.connect(root/'ledger-full.db');c.executemany('INSERT INTO requests(request_id,key,body_sha,status) VALUES(?,?,?,?)',[(str(i),str(i),'synthetic','SUPERSEDED') for i in range(128)]);c.commit();c.close()
            r=run('ledger-full.db',{'op':'enqueue','request_id':'overflow','envelope':ecur},2);check('Finite request ledger refuses overflow instead of dropping idempotence history',r['reason']=='LEDGER_BACKPRESSURE','synthetic terminal ledger capacity fixture')
            try:A.Store(A.CHECKOUT,'unsafe.db',bridge);refused=False
            except A.Refused:refused=True
            check('Storage outside marked disposable child directory refused',refused and not (A.CHECKOUT/'unsafe.db').exists())
            peak_files=sum(p.stat().st_size for p in root.rglob('*') if p.is_file())
        except BaseException as ex:
            failure={'type':type(ex).__name__,'message':str(ex)[:1200]}
            records.append({'name':'runner completion','status':'FAIL','detail':failure})
        finally:
            # Verify final cleanup target remains the exact disposable workspace.
            assert root.parent==A.CHECKOUT and root.name.startswith('resilience-p1-')
    check('All disposable storage cleaned up',not root.exists(),'resource boundary')
    check('All 51 fixed PR220/221 files remain unchanged',identities()==before,'baseline identity only; prior suites not rerun')
    result={'status':'FAIL' if failure else 'PASS','started_utc':start.isoformat(),'finished_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'elapsed_seconds':time.perf_counter()-timer,'checks':len(records),'records':records,'state_hash_proofs':proofs,'actual_process_commands':commands,'temporary_bytes_at_final_sampling':peak_files,'baseline_artifact_count':len(before),'baseline_git_blobs':before,'tested_source_sha256':{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ['contract_bridge.cjs','durable_adapter.py','test_integration.py','runtime_pins.json','baseline_pins.json']},'existing_suites_rerun':0,'network_requests':0,'gpu_calls':0,'hardware_queries':0,'browser_engine_runs':0,'runtime':{'python':sys.version.split()[0],'node':subprocess.check_output([args.node,'--version'],text=True).strip()},'limits':['Actual process termination, not electrical outage','Disk-full exception only','Same-disk backup','Original PR220 contract/controller and non-browser renderer; no production adapter or browser installation']}
    evidence=HERE/'evidence';evidence.mkdir(exist_ok=True)
    filename='integration_results.json' if not failure else 'integration_failed_attempt.json'
    (evidence/filename).write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['records','actual_process_commands']},indent=2));
    if failure:print(json.dumps(failure));sys.exit(1)
if __name__=='__main__':main()
