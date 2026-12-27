import tempfile
import unittest
from pathlib import Path
import r3state as r


class Queue(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db=Path(tmp.name)/"ledger"
        r.init(self.db)
        self.p=r.APPROVED
        self.mid=r.submit(self.p,self.db)
        self.event=dict(topic="mission.r3.authorized",payload=r.ticket_body(self.p))

    def accept(self):
        r.grant(self.p,self.event,self.db)

    def test_deny(self):
        self.assertRaises(ValueError,r.claim,self.event,self.db)
        r.control(self.mid,"deny",self.db)
        self.assertRaises(ValueError,self.accept)

    def test_sealed(self):
        self.accept()
        r.seal("test",self.db)
        self.assertRaises(ValueError,r.claim,self.event,self.db)

    def test_scope(self):
        for key,value in dict(cost=True,private=True,gpu=False,run='x',workflow="other",cmd="no").items():
            self.assertRaises(ValueError,r.model,dict(self.p,**{key:value}))
        self.assertRaises(ValueError,r.grant,self.p,dict(self.event,payload={}),self.db)
        self.assertRaises(ValueError,r.grant,dict(self.p,end="Sanya"),self.event,self.db)

    def test_replay(self):
        self.accept()
        self.assertRaises(ValueError,self.accept)
        self.assertRaises(ValueError,r.claim,dict(self.event,topic="stale"),self.db)
        r.claim(self.event,self.db)
        self.assertRaises(ValueError,r.claim,self.event,self.db)

    def test_graph(self):
        self.accept()
        with r.transaction(self.db) as c:
            c.execute("UPDATE node SET parents='[]' WHERE id='decode'")
        self.assertRaises(ValueError,r.claim,self.event,self.db)

    def test_attempts(self):
        self.accept()
        r.claim(self.event,self.db)
        self.assertRaises(ValueError,r.begin,"encode",self.db)
        r.begin("preflight",self.db)
        r.retry("preflight",self.db)
        r.begin("preflight",self.db)
        self.assertRaises(ValueError,r.retry,"preflight",self.db)
        self.assertRaises(ValueError,r.finish,"preflight","bad",self.db)

    def test_controls(self):
        self.accept()
        r.claim(self.event,self.db)
        for action,expected in [("pause","pause"),("resume",""),("cancel","cancel")]:
            r.control(self.mid,action,self.db)
            self.assertEqual(r.status(self.db)["control"],expected)
        self.assertRaises(ValueError,r.control,self.mid,"resume",self.db)
