# Registering a tracked task
The freshness gate reads a task that was registered by the same connection, so register it once with that connection's token (**Read and open DRs**). Run this with `DHUB_PROJECT` and `DHUB_AGENT_TOKEN` set in your private environment; it prints only the task ID.
```python
import json, os
from urllib.request import Request, urlopen

def call(name, arguments):
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": arguments}}
    request = Request("https://symbrel.com/mcp/agent", data=json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + os.environ["DHUB_AGENT_TOKEN"],
        "Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    with urlopen(request, timeout=15) as response:
        result = json.load(response)["result"]
    if result.get("isError"):
        raise SystemExit(name + " was refused. Check the connection's permissions.")
    return json.loads(result["content"][0]["text"])

project = os.environ["DHUB_PROJECT"]
context = call("get_company_context", {"project": project})
# List only the decisions this work relies on; a change to any of them makes the task stale.
relies_on = {"your-project/area/decision-id"}
references = [{"id": o["id"], "version": o["version"]} for o in context["objects"] if o["id"] in relies_on]
task = call("register_task", {"project": project, "contextRevision": context["revision"],
                              "title": "Describe the work", "references": references})
print(task["id"])
```
Set the printed ID as the gate's `task_id`. When a referenced decision changes, the gate blocks until the task is realigned with `revalidate_task`.
