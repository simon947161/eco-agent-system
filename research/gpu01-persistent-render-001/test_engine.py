import json, sys, subprocess, time, tempfile, unittest
from pathlib import Path
import engine as e

class Recovery(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        (self.root/".disposable-fixture").touch()
        self.d=self.root/"local"
        base=json.loads(Path("jobs.json").read_bytes())[0]
        self.rows=[dict(base,id=i,output=i+".json",deps=d) for i,d in zip("abcd",[[],["a"],["b"],[]])]
        self.write()

    def write(self):
        (self.root/"jobs.json").write_bytes(e.encode(self.rows))

    def call(self,cmd="run",wait=True):
        script=e.ROOT/"test_fixture.py" if time.time()>=e.deadline else e.ROOT/"engine.py"
        p=subprocess.Popen([sys.executable,str(script),cmd],cwd=self.root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        return p.wait(timeout=12) if wait else p

    def state(self):
        for n in range(10):
            try:
                return json.loads((self.d/"manifest.json").read_bytes())
            except (PermissionError,FileNotFoundError):
                if n==9:
                    raise
                time.sleep(.01)

    def test_bad_graph(self):
        for change in [dict(deps=["c"]),dict(deps=["x"]),dict(id="b",output="b.json"),dict(output="../x"),dict(cost=1)]:
            with self.assertRaises(ValueError):
                e.plan([dict(self.rows[0],**change)]+self.rows[1:])

    def test_guards(self):
        for kw in [dict(free=0),dict(temp=80)]:
            with self.assertRaises(InterruptedError):
                e.guard(**kw)
        with self.assertRaises(ValueError):
            e.valid(self.rows[0],b"{}","x")

    def test_kill_lock_resume(self):
        self.rows[1]["delay"]=2
        self.write()
        p=self.call(wait=False)
        self.addCleanup(lambda: (p.kill(),p.wait()) if p.poll() is None else None)
        for _ in range(100):
            time.sleep(.02)
            if (self.d/"a.json").exists() and self.state().get("b",{}).get("state")=="RUNNING": break
        a=self.state()["a"]
        self.assertNotEqual(self.call(),0)
        p.kill()
        p.wait()
        self.assertEqual(self.call("resume"),0)
        self.assertEqual(a,self.state()["a"])
        self.assertEqual(self.state()["b"]["attempt"],2)

    def test_targeted(self):
        self.assertEqual(self.call(),0)
        old=self.state()
        (self.d/"b.json").write_bytes(b"{}")
        self.assertNotEqual(self.call("verify"),0)
        self.assertEqual(self.call("resume"),0)
        new=self.state()
        self.assertEqual([i for i in old if old[i]!=new[i]],["b","c"])
        (self.d/"c.json").unlink()
        self.assertNotEqual(self.call("verify"),0)

    def test_stop(self):
        self.call("pause")
        self.assertNotEqual(self.call(),0)
        self.assertEqual(self.call("resume"),0)
        self.assertEqual(self.call("verify"),0)

    def test_approval(self):
        self.rows[1]["approval"]=True
        self.write()
        self.assertNotEqual(self.call(),0)
        self.assertEqual(self.state()["c"]["state"],"BLOCKED")
