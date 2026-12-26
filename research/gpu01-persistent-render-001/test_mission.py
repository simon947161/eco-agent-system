import unittest
import mission as m


class Mission(unittest.TestCase):
    def test_every_boundary(self):
        event=dict(topic="mission.local.reviewed",timestamp_ms=m.limits.START*1000,
            payload=dict(run_id=m.limits.RUN,mission=m.MISSION,plan=m.PLAN,jobs=m.JOBS,
            policy="A1",action="stage isolated Living Earth R2 local queue",mode="manual-local",interactive=False))
        grant=dict(run_id=m.limits.RUN,jobs_sha256=m.JOBS)
        soak=dict(state="VALIDATED",iterations=120,elapsed_s=3600,run_id=m.limits.RUN,engine_sha="abc")
        m.check(event,grant,soak,"abc")
        for key in event["payload"]:
            with self.assertRaises(PermissionError):
                m.check(dict(event,payload={**event["payload"],key:"altered"}),grant,soak,"abc")
        for partial in [dict(state="RUNNING"),dict(iterations=1),dict(elapsed_s=1),dict(engine_sha="other")]:
            with self.assertRaises(PermissionError):
                m.check(event,grant,{**soak,**partial},"abc")
        with self.assertRaises(PermissionError):
            m.check(dict(event,command="not allowed"),grant,soak,"abc")
