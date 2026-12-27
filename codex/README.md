# Codex
Install the local plugin directory using the documented Codex plugin installation flow. The manifest uses the supported compatibility layout; OAuth requires authorization in the host. Alternatively, configure a dedicated Codex runtime credential with this TOML (merge, do not overwrite):
```toml
[mcp_servers.symbrel]
url = "https://symbrel.com/mcp/agent"
bearer_token_env_var = "DHUB_AGENT_TOKEN"
```
Set the scoped token privately. Restart Codex and list MCP servers. Call get_connection_context then get_company_context and verify the actual Drepo, project, revision and permissions. Add the AGENTS.md block. The OAuth plugin and token-based MCP configuration are alternative routes; do not install both under the same name.

Optional lifecycle refresh: the shared Claude-compatible hook can be evaluated against the installed Codex hook event/output schema, but is not enabled by default. Do not claim cross-host hook compatibility until tested.

## Local installation (tested)
From this integration bundle root, run:
```sh
codex plugin marketplace add .
codex plugin add symbrel@symbrel-integrations
codex plugin list
```
Then authorize the intended Symbrel workspace in the host. The local package installation does not establish a live OAuth connection.
