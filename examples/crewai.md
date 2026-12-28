# CrewAI
Create one scoped CrewAI connection per agent or trusted runtime and set the private environment values. Give each agent only its own authorized context tool.
```python
from symbrel_integrations import Runtime, crew_context_tool, crew_guarded_tool

runtime = Runtime.from_env()
context_tool = crew_context_tool(runtime)

def preview_invoice(invoice_id: str) -> str:
    """Preview an invoice without making changes."""
    return "Preview only: " + invoice_id

protected_tool = crew_guarded_tool(runtime, "T-1", preview_invoice)
# Use a real tracked task ID and include these tools in the relevant CrewAI Agent.
```
`crew_guarded_tool` needs a **Read and open DRs** connection and a task that this same connection [registered](register-task.md); `crew_context_tool` works with a read-only one. The task ID is trusted host configuration, not a model argument. No automatic decision submission or settlement. Use a separate credential per independently authorized agent; do not share context in an untrusted multi-tenant crew. Failures must stop the protected action; do not retry an effect automatically or add an unguarded duplicate tool.

Run `python -m symbrel_integrations` to verify a live scoped read without displaying decision values.
