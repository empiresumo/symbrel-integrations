# Symbrel integrations

**Like GitHub for decisions.**
Keep your Agents and Humans updated on all company decisions.

Symbrel is the authoritative company decision repository. A Drepo is where the decisions live. A DR is a decision request: a proposed change, not an approval. Humans settle DRs; agents work from approved versions.

| Integration | Setup |
| --- | --- |
| AGENTS.md | [Generate instructions](agents-md/README.md) |
| Claude Code | [OAuth plugin and optional runtime](claude-code/README.md) |
| Codex | [Plugin and configuration](codex/README.md) |
| MCP Registry | [Remote server metadata and publication checklist](mcp/README.md) |
| LangGraph | [Workflow adapter](examples/langgraph.md) |
| CrewAI | [Tool gate and context provider](examples/crewai.md) |

Use dedicated, project-scoped credentials. Never commit tokens, decision snapshots or customer material. These adapters do not approve decisions or certify compliance. A fresh task check is not policy evaluation, and it cannot protect tools that bypass the wrapper. Runtime adapters require the corresponding provider connection in your Symbrel deployment.

Python 3.10+; core runtime has no third-party dependency. Test with `python -m unittest discover -s tests -v`. Install locally using `pip install .`. Preview source only: provider marketplace listings and live scoped runtime interoperability are not certified. Run framework smoke tests with the matching dependencies installed before production.

## Verification
CI runs the actual LangGraph and CrewAI frameworks, Claude Code package validation, registry schema validation, and anonymous production security checks. A successful framework smoke test uses synthetic context and does not establish a real user's authorization. To verify a dedicated, already-authorized runtime connection locally, install the matching extra and run `python examples/live_verify.py langgraph` or `python examples/live_verify.py crewai`. Use a private environment, never a public CI secret or shared log. The verifier emits only revision and count.

## Python package and live verification

See [release and private verification instructions](examples/release-checklist.md). Public PyPI distribution is not yet verified. The CLI `symbrel-verify` checks context retrieval and the current-task gate with dedicated scoped credentials. It does not execute external actions or expose decision contents.

Official MCP Registry listing: [com.symbrel/decisions v0.1.0](https://registry.modelcontextprotocol.io/v0.1/servers/com.symbrel%2Fdecisions/versions/0.1.0). Registry publication does not certify individual provider authorization.
