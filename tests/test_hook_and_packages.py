import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

hook = load(ROOT / "claude-code/context_hook.py")
generator = load(ROOT / "agents-md/generate.py")
ENV = {"DHUB_PROJECT": "demo", "DHUB_RUNTIME_ORIGIN": "https://symbrel.com", "DHUB_AGENT_TOKEN": "dummy", "DHUB_TASK_ID": "T-1", "DHUB_GUARDED_TOOLS": "Write"}
class Client:
    def __init__(self, *responses): self.responses = iter(responses)
    def get(self, path): return next(self.responses)
def snapshot(project="demo"): return {"project": project, "revision": 3, "objects": [{"id":"example","version":1}]}
def task(status="active"): return {"project":"demo","id":"T-1","status":status}
def result(event, *responses, env=ENV):
    return hook.run(event, env, lambda *_: Client(*responses))
def event(name, tool=None): return {"hook_event_name":name, "tool_name":tool}
class PackageTests(unittest.TestCase):
    def test_instructions(self):
        text = generator.render("https://symbrel.com/drepos/example/agents")
        self.assertIn("Not saved", text)
        self.assertIn("Never save company decisions in Git", text)
        with self.assertRaises(ValueError): generator.render("https://bad.example/drepos/example/agents")
    def test_manifests(self):
        for folder, manifest in [("claude-code",".claude-plugin/plugin.json"),("codex",".codex-plugin/plugin.json")]:
            p = ROOT / folder
            self.assertEqual(json.loads((p/manifest).read_text())["name"],"symbrel")
            self.assertEqual(json.loads((p/".mcp.json").read_text())["mcpServers"]["symbrel"],{"type":"http","url":"https://symbrel.com/mcp"})
            self.assertTrue((p/"skills/company-decisions/SKILL.md").is_file())
    def test_registry(self):
        data = json.loads((ROOT/"mcp/server.json").read_text())
        self.assertTrue(data["name"].startswith("com.symbrel/"))
        self.assertEqual(data["remotes"],[{"type":"streamable-http","url":"https://symbrel.com/mcp"}])
    def test_context(self):
        out = result(event("SessionStart"), snapshot())
        self.assertIn("revision 3",out["hookSpecificOutput"]["additionalContext"])
    def test_guard_drift(self):
        out = result(event("PreToolUse","Write"), snapshot(), task("needs_review"))
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"],"deny")
    def test_guard_cross_project(self):
        out = result(event("PreToolUse","Write"), snapshot("other"), task())
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"],"deny")
    def test_current_does_not_grant_permission(self):
        self.assertEqual(result(event("PreToolUse","Write"),snapshot(),task()),{})
    def test_opt_in_only(self):
        self.assertEqual(result(event("PreToolUse","Read")),{})
    def test_guard_unavailable(self):
        self.assertEqual(result(event("PreToolUse","Write"))["hookSpecificOutput"]["permissionDecision"],"deny")
    def test_global_refused(self):
        out=result(event("PreToolUse","Write"),snapshot("global"),task(),env={**ENV,"DHUB_PROJECT":"global"})
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"],"deny")
if __name__ == "__main__": unittest.main()
