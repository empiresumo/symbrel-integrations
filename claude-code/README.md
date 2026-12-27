# Claude Code
The [Symbrel Claude plugin source](https://github.com/empiresumo/symbrel-claude-plugin) connects to the OAuth MCP server. Test this local preview with `claude --plugin-dir ./claude-code` in a disposable project and authorize the intended Drepo. This is not a claim of official marketplace approval. Run /mcp, then ask Claude to read current company context.
For the dedicated runtime, configure a project-local MCP entry using private environment credentials:
```json
{"mcpServers":{"symbrel":{"type":"http","url":"https://symbrel.com/mcp/agent","headers":{"Authorization":"Bearer ${DHUB_AGENT_TOKEN}"}}}}
```
Merge, don't overwrite. Never commit the actual token. Add the AGENTS.md note to CLAUDE.md. The optional lifecycle hook in this repository is separate from the OAuth plugin and needs explicit user opt-in.

## Optional context refresh hook
Copy context_hook.py into a trusted local location, configure DHUB_RUNTIME_ORIGIN, DHUB_PROJECT and DHUB_AGENT_TOKEN privately, and manually merge a SessionStart / UserPromptSubmit command hook that runs `python3 /absolute/trusted/path/context_hook.py`. Check the installed Claude Code hook schema and test in a disposable project first. This hook can send authorized company context to the Claude host; only enable with owner consent. It never writes decision records and protected tool checks are off by default. To enable them, configure DHUB_GUARDED_TOOLS and DHUB_TASK_ID explicitly; the hook only denies stale or unavailable tasks, never grants a host permission. No auto-approval or universal enforcement.

A local marketplace manifest is also provided at the integration bundle root. In Claude Code, use `/plugin marketplace add /absolute/path/to/integrations` and `/plugin install symbrel@symbrel-integrations`. Authorization in the host is still required. The optional hook is not registered automatically.
