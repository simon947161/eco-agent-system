import test_engine
import unittest, json
import engine as e
import limits


class Boundaries(unittest.TestCase):
    setUp=test_engine.Recovery.setUp
    write=test_engine.Recovery.write
    call=test_engine.Recovery.call
    state=test_engine.Recovery.state

    def test_empty_and_partial(self):
        self.assertEqual(self.call("verify"),1)
        self.assertFalse((self.d/"manifest.json").exists())
        self.assertEqual(self.call(),0)
        rows=self.state()
        del rows["a"]
        e.save(self.d/"manifest.json",e.encode(rows))
        self.assertEqual(self.call("verify"),1)
        self.assertEqual(self.call("resume"),0)
        self.assertEqual(self.call("verify"),0)

    def test_seal_is_terminal(self):
        self.assertEqual(self.call(),0)
        self.call("stop")
        self.assertEqual(self.call("seal"),0)
        before=self.state()
        for command in ["run","resume"]:
            self.assertNotEqual(self.call(command),0)
        self.assertTrue((self.d/"STOP").exists())
        self.assertEqual(self.call("verify"),0)
        self.assertEqual(before,self.state())

    def test_guards(self):
        for key,value in [(0,75),(1,float('nan')),(2,7001),(3,101),(4,1),(5,"unknown")]:
            args=[40,20,1400,10,5*2**30,"Not Active"]
            args[key]=value
            with self.assertRaises(InterruptedError):
                limits.telemetry(*args)
        limits.telemetry(40,12,1555,5,5*2**30,"Active")
        with self.assertRaises(InterruptedError):
            limits.telemetry(40,12,1555,5,5*2**30,"Active")
        limits.slow=0

    def test_synthetic_replay(self):
        from test_fixture import replay
        with self.assertRaises(PermissionError):
            replay("run")
        import subprocess, sys
        r=subprocess.run([sys.executable,str(e.ROOT/"test_fixture.py"),"run"],cwd=self.root,capture_output=True)
        self.assertEqual(r.returncode,0)
        self.assertEqual(self.call("verify"),0)

    def test_reserved_and_movie(self):
        for change in [dict(id="manifest",output="manifest.json"),
                       dict(id="grant",output="grant.json"),
                       dict(executor="movie",profile="singleGPU",output="a.mp4",validation="mp4"),
                       dict(approval=0)]:
            with self.assertRaises(ValueError):
                e.plan([dict(self.rows[0],**change)])
