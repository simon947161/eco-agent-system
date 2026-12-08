"""Disposable local-consumer continuity model, not integrated or deployed software.
SQLite DELETE journal + FULL synchronous. Inputs are PR220's fixed offline packets.
No network, publisher, scheduler, shutdown call or OS configuration capability.
"""
import hashlib,json,os,sqlite3
from pathlib import Path
def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def sha(value):return hashlib.sha256(value.encode()).hexdigest()
def connect(path):
    db=sqlite3.connect(path,timeout=2,isolation_level=None)
    db.execute('PRAGMA journal_mode=DELETE');db.execute('PRAGMA synchronous=FULL')
    db.executescript('CREATE TABLE IF NOT EXISTS checkpoint(id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL, digest TEXT NOT NULL);CREATE TABLE IF NOT EXISTS applied(key TEXT PRIMARY KEY);CREATE TABLE IF NOT EXISTS queue(key TEXT PRIMARY KEY, body TEXT NOT NULL);')
    return db
def state(path):
    db=sqlite3.connect('file:'+Path(path).as_posix()+'?mode=ro',uri=True)
    try:
        if db.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise ValueError('DATABASE_INTEGRITY')
        row=db.execute('SELECT body,digest FROM checkpoint WHERE id=1').fetchone()
        if not row:return None
        if sha(row[0])!=row[1]:raise ValueError('CHECKPOINT_HASH')
        return json.loads(row[0])
    finally:db.close()
def apply(path,payload,expected_digest,fault='none'):
    body=canonical(payload)
    if sha(body)!=expected_digest:raise ValueError('UNTRUSTED_CHECKPOINT_INPUT')
    db=connect(path);key=payload['input']['blob']+':'+str(payload['consumer_schema'])
    try:
        db.execute('BEGIN IMMEDIATE')
        if db.execute('SELECT 1 FROM applied WHERE key=?',(key,)).fetchone():db.rollback();return 'DUPLICATE_NO_EFFECT'
        prior=db.execute('SELECT body FROM checkpoint WHERE id=1').fetchone()
        if prior and payload['cutoff']<json.loads(prior[0])['cutoff']:raise ValueError('REGRESSING_CUTOFF')
        db.execute('INSERT OR REPLACE INTO checkpoint VALUES(1,?,?)',(body,sha(body)))
        db.execute('INSERT INTO applied VALUES(?)',(key,))
        db.execute('DELETE FROM queue WHERE key=?',(key,))
        if fault=='disk_full_model':raise sqlite3.OperationalError('SIMULATED_DISK_FULL')
        if fault=='exit_before_commit':os._exit(71)
        db.commit()
        if fault=='exit_after_commit':os._exit(72)
        return 'COMMITTED'
    except BaseException:
        db.rollback();raise
    finally:db.close()
def enqueue(path,key,request):
    body=canonical(request)
    if len(body.encode())>4096:raise ValueError('QUEUE_ITEM_TOO_LARGE')
    db=connect(path)
    try:
        db.execute('BEGIN IMMEDIATE')
        if db.execute('SELECT 1 FROM queue WHERE key=?',(key,)).fetchone():db.rollback();return 'DUPLICATE_QUEUE'
        count,size=db.execute('SELECT count(*),coalesce(sum(length(CAST(body AS BLOB))),0) FROM queue').fetchone()
        if count>=4 or size+len(body.encode())>16384:raise ValueError('QUEUE_FULL_BACKPRESSURE')
        db.execute('INSERT INTO queue VALUES(?,?)',(key,body));db.commit();return 'QUEUED'
    except BaseException:db.rollback();raise
    finally:db.close()
def backup(path,target):
    source=sqlite3.connect(path);dest=sqlite3.connect(target)
    try:source.backup(dest)
    finally:dest.close();source.close()
    state(target)
def recover(primary,backup_path):
    try:return {'status':'VERIFIED_LOCAL','state':state(primary)}
    except (sqlite3.Error,ValueError):
        try:return {'status':'BACKUP_RECOVERY_STALE_REVALIDATION_REQUIRED','state':state(backup_path)}
        except (sqlite3.Error,ValueError):return {'status':'FAIL_CLOSED','state':None}
if __name__=='__main__':
    import sys
    mode,path=sys.argv[1:3]
    if mode=='read':print(canonical(state(path)))
    elif mode=='apply':
        payload=json.loads(Path(sys.argv[3]).read_text(encoding='utf8'))
        print(apply(path,payload,sys.argv[4],sys.argv[5]))

