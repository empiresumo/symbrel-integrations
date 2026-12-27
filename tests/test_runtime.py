import io
import json
import unittest
import asyncio
from symbrel_integrations import Runtime, ContextUnavailable, TaskNotCurrent, freshness_node, context_node, guard_tool

TOKEN = "dhub_" + "x" * 43
class Opener:
    def __init__(self, payloads):
        self.payloads = iter(payloads)
        self.calls = []
    def open(self, request, timeout):
        self.calls.append((request.full_url, request.get_header("Authorization"), timeout))
        payload = next(self.payloads)
        if isinstance(payload, Exception):
            raise payload
        return io.BytesIO(json.dumps(payload).encode())

def client(*payloads):
    return Runtime("https://symbrel.com", "demo", TOKEN, opener=Opener(payloads))
def snapshot(revision=3, project="demo"):
    return {"project":project,"revision":revision,"objects":[{"id":"demo/policy/example","version":1}]}
def task(status="active", project="demo"):
    return {"id":"T-1","project":project,"status":status}

class Tests(unittest.TestCase):
    def test_scoped_context(self):
        c = client(snapshot())
        self.assertEqual(context_node(c)({})["symbrel_revision"], 3)
        self.assertEqual(c._opener.calls[0], ("https://symbrel.com/runtime/context?project=demo", "Bearer "+TOKEN, 5))
    def test_reject_cross_project(self):
        with self.assertRaises(ContextUnavailable): client(snapshot(project="other")).context()
    def test_reject_bad_revision(self):
        with self.assertRaises(ContextUnavailable): client(snapshot(True)).context()
    def test_no_secret_error(self):
        with self.assertRaises(ContextUnavailable) as e: client(RuntimeError(TOKEN)).context()
        self.assertNotIn(TOKEN,str(e.exception))
    def test_no_insecure_origin(self):
        with self.assertRaises(ValueError): Runtime("http://remote.test","demo",TOKEN)
    def test_guard_drift(self):
        effects = []
        f = guard_tool(client(snapshot(),task("needs_review")), "T-1", lambda: effects.append(1))
        with self.assertRaises(TaskNotCurrent): f()
        self.assertEqual(effects,[])
    def test_task_scope(self):
        with self.assertRaises(TaskNotCurrent): client(task(project="other")).require_current_task("T-1")
    def test_gate_current(self):
        self.assertEqual(freshness_node(client(snapshot(),task()),"T-1")({"symbrel_revision":3}),{"symbrel_revision":3})
    def test_gate_stale_snapshot(self):
        with self.assertRaises(ContextUnavailable): freshness_node(client(snapshot(4),task()),"T-1")({"symbrel_revision":3})
    def test_guard_sync(self):
        self.assertEqual(guard_tool(client(snapshot(),task()),"T-1",lambda x:x+1)(2),3)
    def test_guard_async(self):
        async def f(): return "ok"
        self.assertEqual(asyncio.run(guard_tool(client(snapshot(),task()),"T-1",f)()),"ok")
    def test_task_id_is_host_input(self):
        with self.assertRaises(TaskNotCurrent): client().require_current_task("../context")
