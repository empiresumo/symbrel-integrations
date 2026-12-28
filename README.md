# Symbrel integrations

**Like GitHub for decisions.**
Keep your Agents and Humans updated on all company decisions.

Different AI agents. One source of truth. This package stops a LangGraph, CrewAI or plain Python action when its tracked task is no longer current with your company decisions.

```bash
pip install symbrel-integrations
```

```python
from symbrel_integrations import Runtime, guard_tool

runtime = Runtime.from_env()  # DHUB_PROJECT, DHUB_RUNTIME_ORIGIN, DHUB_AGENT_TOKEN

def preview_invoice(invoice_id):
    return "Preview only: " + invoice_id

# "T-1" is a task this same connection registered
safe_preview = guard_tool(runtime, "T-1", preview_invoice)
print(safe_preview("INV-7"))  # raises instead of running if the task is not current
```

The check needs a Symbrel account and a **Read and open DRs** connection. See [Connections and the freshness gate](https://github.com/empiresumo/symbrel-integrations#connections-and-the-freshness-gate).

Symbrel is the authoritative company decision repository. A Drepo is where the decisions live. A DR is a decision request: a proposed change, not an approval. Humans settle DRs; agents work from approved versions.

| Integration | Setup |
| --- | --- |
| AGENTS.md | [Generate instructions](https://github.com/empiresumo/symbrel-integrations/blob/main/agents-md/README.md) |
| Claude Code | [OAuth plugin and optional runtime](https://github.com/empiresumo/symbrel-integrations/blob/main/claude-code/README.md) |
| Codex | [Plugin and configuration](https://github.com/empiresumo/symbrel-integrations/blob/main/codex/README.md) |
| MCP Registry | [Remote server metadata and publication checklist](https://github.com/empiresumo/symbrel-integrations/blob/main/mcp/README.md) |
| LangGraph | [Workflow adapter](https://github.com/empiresumo/symbrel-integrations/blob/main/examples/langgraph.md) |
| CrewAI | [Tool gate and context provider](https://github.com/empiresumo/symbrel-integrations/blob/main/examples/crewai.md) |

Use dedicated, project-scoped credentials. Never commit tokens, decision snapshots or customer material. These adapters do not approve decisions or certify compliance. A fresh task check is not policy evaluation, and it cannot protect tools that bypass the wrapper. Runtime adapters require the corresponding provider connection in your Symbrel deployment.

Python 3.10+; core runtime has no third-party dependency. Install from PyPI with `pip install symbrel-integrations`, or add a framework: `pip install "symbrel-integrations[langgraph]"` or `pip install "symbrel-integrations[crewai]"`. For development, test with `python -m unittest discover -s tests -v` and install a checkout with `pip install .`. Provider marketplace listings are not certified. Run framework smoke tests with the matching dependencies installed before production.

## Connections and the freshness gate

Reading decisions needs only a **Read only** connection. The freshness gate (`freshness_node`, `guard_tool`, `crew_guarded_tool`, `symbrel-verify`) needs a connection with **Read and open DRs**, for two reasons:

- Symbrel shows a tracked task only to the connection that registered it.
- A read-only connection cannot register tasks, so with one the gate always fails closed.

Use one such connection per trusted runtime, scoped to a single project where possible. It can also propose changes (open DRs), so protect its token and keep it away from model-controlled code. Give agents that only need to read their own read-only connection.

Register the task from the same connection, once, before running the gate: call the `register_task` tool on `https://symbrel.com/mcp/agent` (see [registering a task](https://github.com/empiresumo/symbrel-integrations/blob/main/examples/register-task.md)). A replacement or rotated connection does not inherit earlier tasks: register them again.

## License

[Apache-2.0](https://github.com/empiresumo/symbrel-integrations/blob/main/LICENSE). Copyright 2026 Symbrel. The license covers this code, not the Symbrel service or name.

## Verification
CI runs the actual LangGraph and CrewAI frameworks, Claude Code package validation, registry schema validation, and anonymous production security checks. A successful framework smoke test uses synthetic context and does not establish a real user's authorization. To verify a dedicated, already-authorized runtime connection locally, install the matching extra and run `python examples/live_verify.py langgraph` or `python examples/live_verify.py crewai`. Use a private environment, never a public CI secret or shared log. The verifier emits only revision and count.

## Python package and live verification

See [release and private verification instructions](https://github.com/empiresumo/symbrel-integrations/blob/main/examples/release-checklist.md). Package page: [symbrel-integrations on PyPI](https://pypi.org/project/symbrel-integrations/). The CLI `symbrel-verify` checks context retrieval and the current-task gate with dedicated scoped credentials. It does not execute external actions or expose decision contents.

Official MCP Registry listing: [com.symbrel/decisions v0.1.0](https://registry.modelcontextprotocol.io/v0.1/servers/com.symbrel%2Fdecisions/versions/0.1.0). Registry publication does not certify individual provider authorization.
