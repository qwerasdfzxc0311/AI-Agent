import threading, time, unittest
from types import SimpleNamespace
from agent.runtime.dashboard import TaskManager, create_server

class FakeEngine:
    def __init__(self):
        self.gateway=SimpleNamespace(describe=lambda:[{"name":"workspace.read"}])
        self.workspace="/tmp/workspace"
    def run(self,request,approve_plan=None,approve_action=None):
        return {"state":"COMPLETE","task_id":"fake","request":request}

class DashboardTests(unittest.TestCase):
    def test_task_manager_runs_and_records_result(self):
        manager=TaskManager(FakeEngine()); task_id=manager.submit("do test")
        for _ in range(100):
            task=manager.task(task_id)
            if task["state"]=="COMPLETE": break
            time.sleep(.01)
        self.assertEqual(manager.task(task_id)["state"],"COMPLETE")
    def test_approval_requires_explicit_decision(self):
        manager=TaskManager(FakeEngine(),approval_ttl=2)
        result=[]; spec=SimpleNamespace(name="deploy")
        worker=threading.Thread(target=lambda:result.append(manager.request_approval(spec,{"target":"prod"})))
        worker.start()
        for _ in range(100):
            state=manager.snapshot()["approvals"]
            if state: break
            time.sleep(.01)
        self.assertTrue(manager.decide(state[0]["id"],True))
        worker.join(timeout=1); self.assertEqual(result,[True])
    def test_dashboard_refuses_remote_binding(self):
        with self.assertRaises(ValueError): create_server(FakeEngine(),host="0.0.0.0")

if __name__=="__main__": unittest.main()
