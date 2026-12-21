"""Bounded disposable integration: unchanged PR220 controller + PR221 SQLite primitives.
No service, network, publisher, browser automation or production storage interface.
"""
import argparse,datetime as dt,hashlib,importlib.util,json,os,re,sqlite3,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
CHECKOUT=HERE.parents[2]
MAX_ITEM=300000
MAX_QUEUE_BYTES=900000
MAX_QUEUE_ITEMS=4
MAX_LEDGER=128

class Refused(ValueError):pass

def need(ok,code):
    if not ok:raise Refused(code)

def parse(text):
    def pairs(items):
        out={}
        for key,value in items:
            need(key not in out,'DUPLICATE_JSON_KEY');out[key]=value
        return out
    def constant(_):raise Refused('NONFINITE_JSON')
    return json.loads(text,object_pairs_hook=pairs,parse_constant=constant)

class Bridge:
    def __init__(self,pr220,pr221,node):
        self.pr220=Path(pr220).resolve();self.node=str(node)
        self.pins=parse((HERE/'runtime_pins.json').read_text())
        source=Path(pr221).resolve()/'durable_model.py'
        need(hashlib.sha256(source.read_bytes()).hexdigest()==self.pins['durable_model.py']['sha256'],'PR221_HASH')
        spec=importlib.util.spec_from_file_location('pinned_pr221_model',source)
        self.model=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.model)

    def call(self,request):
        raw=self.model.canonical(request);need(len(raw.encode())<=400000,'BRIDGE_INPUT_BUDGET')
        result=subprocess.run([self.node,str(HERE/'contract_bridge.cjs'),str(self.pr220)],input=raw,capture_output=True,text=True,encoding='utf8',timeout=15)
        need(len(result.stdout.encode())<=400000,'BRIDGE_OUTPUT_BUDGET')
        try:out=parse(result.stdout)
        except (ValueError,TypeError):raise Refused('BRIDGE_UNAVAILABLE')
        need(result.returncode==0 and out.get('status')=='VERIFIED_OFFLINE',out.get('reason','BRIDGE_REFUSAL'))
        return out

    def capture(self,snapshot,view=None,fault='none'):
        return self.call({'op':'capture','snapshot':snapshot,'view':view or {},'fault':fault})

    def validate(self,envelope):return self.call({'op':'validate','envelope':envelope})

class Store:
    def __init__(self,root,name,bridge):
        raw=Path(root);self.root=raw.resolve();self.bridge=bridge;self.model=bridge.model
        need(not raw.is_symlink() and not raw.is_junction(),'ROOT_LINK')
        need(self.root.parent==CHECKOUT and self.root.name.startswith('resilience-p1-'),'DISPOSABLE_ROOT')
        need((self.root/'.resilience-p1-disposable').read_text()=='offline-test-only','ROOT_MARKER')
        need(re.fullmatch(r'[A-Za-z0-9_-]{1,40}\.db',name) is not None,'DB_NAME')
        self.path=self.root/name
        need(not self.path.is_symlink() and not self.path.is_junction(),'DB_LINK')

    def initialize(self):
        need(not self.path.exists(),'STORE_ALREADY_EXISTS')
        db=self.model.connect(self.path)
        try:
            db.execute('CREATE TABLE requests(seq INTEGER PRIMARY KEY AUTOINCREMENT, request_id TEXT UNIQUE NOT NULL, key TEXT UNIQUE NOT NULL, body_sha TEXT NOT NULL, status TEXT NOT NULL)')
            db.execute('PRAGMA user_version=101')
        finally:db.close()
        return {'status':'INITIALIZED_DISPOSABLE'}

    def db(self,readonly=False):
        db=sqlite3.connect(self.path.as_uri()+('?mode=ro' if readonly else '?mode=rw'),uri=True,timeout=5,isolation_level=None)
        try:
            need(db.execute('PRAGMA user_version').fetchone()[0]==101,'STORE_VERSION')
            if not readonly:db.execute('PRAGMA synchronous=FULL')
            need(db.execute('PRAGMA quick_check').fetchone()[0]=='ok','DATABASE_INTEGRITY')
            return db
        except BaseException:db.close();raise

    def key(self,request_id,envelope):
        return self.model.sha(self.model.canonical({'request_id':request_id,'schema':envelope['schema'],'dependencies':envelope['dependencies'],'provenance':envelope['provenance'],'state_sha256':envelope['state_sha256']}))

    def enqueue(self,request_id,envelope):
        need(isinstance(request_id,str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}',request_id) is not None,'REQUEST_ID')
        body=self.model.canonical(envelope);need(len(body.encode())<=MAX_ITEM,'QUEUE_ITEM_BUDGET')
        self.bridge.validate(envelope);key=self.key(request_id,envelope);digest=self.model.sha(body)
        db=self.db()
        try:
            db.execute('BEGIN IMMEDIATE')
            prior=db.execute('SELECT seq,key,body_sha,status FROM requests WHERE request_id=?',(request_id,)).fetchone()
            if prior:
                need(prior[2]==digest and prior[1]==key,'REQUEST_ID_CONFLICT');db.rollback()
                return {'status':'DUPLICATE_REQUEST','sequence':prior[0],'key':key,'request_status':prior[3]}
            count,size=db.execute('SELECT count(*),coalesce(sum(length(CAST(body AS BLOB))),0) FROM queue').fetchone()
            need(count<MAX_QUEUE_ITEMS and size+len(body.encode())<=MAX_QUEUE_BYTES,'QUEUE_BACKPRESSURE')
            need(db.execute('SELECT count(*) FROM requests').fetchone()[0]<MAX_LEDGER,'LEDGER_BACKPRESSURE')
            seq=db.execute('INSERT INTO requests(request_id,key,body_sha,status) VALUES(?,?,?,?)',(request_id,key,digest,'PENDING')).lastrowid
            db.execute('INSERT INTO queue VALUES(?,?)',(key,body));db.commit()
            return {'status':'QUEUED','key':key,'sequence':seq}
        except BaseException:db.rollback();raise
        finally:db.close()

    def committed(self,db):
        # Request ledger and applied markers must agree in both directions.
        applied={r[0] for r in db.execute('SELECT key FROM applied')}
        ledger={r[0] for r in db.execute("SELECT key FROM requests WHERE status='APPLIED'")}
        need(applied==ledger,'APPLIED_LEDGER_MISMATCH')
        row=db.execute('SELECT body,digest FROM checkpoint WHERE id=1').fetchone()
        if not row:need(not applied,'MISSING_CHECKPOINT');return None
        need(len(row[0].encode())<=MAX_ITEM+4096 and self.model.sha(row[0])==row[1],'CHECKPOINT_HASH')
        outer=parse(row[0]);need(set(outer)=={'sequence','request_id','key','envelope'},'CHECKPOINT_FIELDS')
        need(type(outer['sequence']) is int and outer['sequence']>0 and isinstance(outer['request_id'],str) and isinstance(outer['key'],str),'CHECKPOINT_TYPES')
        e=outer['envelope'];self.bridge.validate(e)
        request=db.execute('SELECT seq,request_id,body_sha,status FROM requests WHERE key=?',(outer['key'],)).fetchone()
        need(request and request==(outer['sequence'],outer['request_id'],self.model.sha(self.model.canonical(e)),'APPLIED'),'CHECKPOINT_LEDGER_MISMATCH')
        need(outer['key']==self.key(outer['request_id'],e),'IDEMPOTENCY_IDENTITY')
        need(db.execute("SELECT max(seq) FROM requests WHERE status='APPLIED'").fetchone()[0]==outer['sequence'],'CHECKPOINT_SEQUENCE')
        return outer

    def replay(self,key,fault='none'):
        need(fault in {'none','exit_before_commit','exit_after_commit','disk_full_exception'},'FAULT_MODE')
        db=self.db()
        try:
            db.execute('BEGIN IMMEDIATE');previous=self.committed(db)
            request=db.execute('SELECT seq,request_id,body_sha,status FROM requests WHERE key=?',(key,)).fetchone();need(request,'UNKNOWN_REQUEST')
            seq,rid,digest,status=request
            need(status in {'PENDING','APPLIED','SUPERSEDED','REGRESSING_SNAPSHOT','SAME_TIME_CHANGED_CONTENT'},'REQUEST_STATUS')
            if status!='PENDING':
                db.rollback();return {'status':'DUPLICATE_NO_EFFECT' if status=='APPLIED' else status,'sequence':seq,'state_sha256':previous['envelope']['state_sha256'] if previous else None}
            row=db.execute('SELECT body FROM queue WHERE key=?',(key,)).fetchone();need(row and self.model.sha(row[0])==digest,'QUEUE_HASH')
            e=parse(row[0]);self.bridge.validate(e);need(key==self.key(rid,e),'QUEUE_IDENTITY')
            # Preserve latest accepted intent, even if the later request is still queued.
            rejected='SUPERSEDED' if seq<db.execute('SELECT max(seq) FROM requests').fetchone()[0] else None
            if previous:
                old=previous['envelope']
                if seq<=previous['sequence']:rejected='SUPERSEDED'
                elif not rejected and (e['cutoff']<old['cutoff'] or dt.datetime.fromisoformat(e['checked_at'].replace('Z','+00:00'))<dt.datetime.fromisoformat(old['checked_at'].replace('Z','+00:00'))):rejected='REGRESSING_SNAPSHOT'
                elif not rejected and e['checked_at']==old['checked_at'] and e['provenance']['blob']!=old['provenance']['blob']:rejected='SAME_TIME_CHANGED_CONTENT'
            if rejected:
                db.execute('UPDATE requests SET status=? WHERE key=?',(rejected,key));db.execute('DELETE FROM queue WHERE key=?',(key,));db.commit()
                return {'status':rejected,'sequence':seq,'state_sha256':previous['envelope']['state_sha256'] if previous else None}
            outer={'sequence':seq,'request_id':rid,'key':key,'envelope':e};body=self.model.canonical(outer)
            db.execute('INSERT OR REPLACE INTO checkpoint VALUES(1,?,?)',(body,self.model.sha(body)))
            db.execute('INSERT INTO applied VALUES(?)',(key,));db.execute('DELETE FROM queue WHERE key=?',(key,));db.execute("UPDATE requests SET status='APPLIED' WHERE key=?",(key,))
            if fault=='disk_full_exception':raise sqlite3.OperationalError('SIMULATED_DISK_FULL')
            if fault=='exit_before_commit':os._exit(71)
            db.commit()
            if fault=='exit_after_commit':os._exit(72)
            return {'status':'COMMITTED','sequence':seq,'state_sha256':e['state_sha256'],'provenance':e['provenance'],'archive_only':True}
        except BaseException:db.rollback();raise
        finally:db.close()

    def read(self,now=None):
        db=self.db(readonly=True)
        try:
            db.execute('BEGIN');outer=self.committed(db)
            if outer is None:return {'status':'EMPTY','state':None}
            e=outer['envelope'];clock=now or dt.datetime.now(dt.timezone.utc)
            need(isinstance(clock,dt.datetime) and clock.tzinfo is not None,'CLOCK_FORMAT')
            age=(clock-dt.datetime.fromisoformat(e['checked_at'].replace('Z','+00:00'))).total_seconds()
            status='RESTORED_VERIFIED_ARCHIVE' if -300<=age<=36*3600 else ('RESTORED_STALE' if age>36*3600 else 'CLOCK_UNCERTAIN_STALE')
            return {'status':status,'state':parse(e['state_json']),'state_json':e['state_json'],'state_sha256':e['state_sha256'],'sequence':outer['sequence'],'provenance':e['provenance'],'source_cutoff':e['cutoff'],'checked_at':e['checked_at'],'check_age_seconds':age,'archive_only':True,'scientific_validation':'PENDING'}
        finally:db.close()

    def backup(self,target):
        need(target.root==self.root and not target.path.exists(),'BACKUP_TARGET')
        need(self.read()['status']!='EMPTY','EMPTY_CHECKPOINT')
        self.model.backup(self.path,target.path)
        result=target.read();need(result['status']!='EMPTY','EMPTY_BACKUP')
        return {'status':'BACKUP_VALIDATED_SAME_DISK','state_sha256':result['state_sha256']}

    def recover(self,backup,now=None):
        try:
            r=self.read(now);need(r['status']!='EMPTY','EMPTY_CHECKPOINT');return {**r,'recovery_source':'primary'}
        except (ValueError,sqlite3.Error,OSError):
            try:
                r=backup.read(now);need(r['status']!='EMPTY','EMPTY_BACKUP')
                return {**r,'status':'BACKUP_RECOVERY_STALE','recovery_source':'same_disk_backup','requires_readmission':True}
            except (ValueError,sqlite3.Error,OSError):return {'status':'FAIL_CLOSED','state':None,'recovery_source':None}

def main():
    sys.stdout.reconfigure(encoding='utf8')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pr220',required=True);p.add_argument('--pr221',required=True);p.add_argument('--node',required=True);p.add_argument('--root',required=True);p.add_argument('--db',default='consumer.db');args=p.parse_args()
    try:
        raw=sys.stdin.buffer.read(400001);need(len(raw)<=400000,'COMMAND_BUDGET');cmd=parse(raw.decode('utf8'))
        bridge=Bridge(args.pr220,args.pr221,args.node);store=Store(args.root,args.db,bridge);op=cmd['op']
        if op=='init':out=store.initialize()
        elif op=='capture':out=bridge.capture(cmd['snapshot'],cmd.get('view'),cmd.get('fault','none'))
        elif op=='enqueue':out=store.enqueue(cmd['request_id'],cmd['envelope'])
        elif op=='replay':out=store.replay(cmd['key'],cmd.get('fault','none'))
        elif op=='read':out=store.read(dt.datetime.fromisoformat(cmd['now']) if 'now' in cmd else None)
        elif op in {'backup','recover'}:
            other=Store(args.root,cmd['other'],bridge);out=store.backup(other) if op=='backup' else store.recover(other)
        else:raise Refused('OPERATION')
        print(json.dumps(out,ensure_ascii=False))
    except (ValueError,TypeError,AttributeError,OverflowError,sqlite3.Error,OSError,KeyError,subprocess.TimeoutExpired) as exc:
        reason=str(exc) if re.fullmatch(r'[A-Z0-9_:.-]+',str(exc)) else type(exc).__name__
        print(json.dumps({'status':'REFUSED','reason':reason}));sys.exit(2)
if __name__=='__main__':main()
