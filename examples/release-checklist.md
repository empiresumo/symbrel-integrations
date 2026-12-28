# Python adapter distribution

The package is [`symbrel-integrations` on PyPI](https://pypi.org/project/symbrel-integrations/):

```sh
python -m pip install 'symbrel-integrations[langgraph]' # or 'symbrel-integrations[crewai]'
```

To verify unreleased changes, install from a trusted checkout instead: `python -m pip install '.[langgraph]'`.

## Live verification (private test environment)

1. In Symbrel, create two provider connections with access only to a disposable test project: one **Read only** (retrieval, isolation and write refusal) and one **Read and open DRs** (freshness gate). [Register a current task](register-task.md) from the second one; a read-only connection cannot register or see it. Never use a shared token or publish it in CI, shell history, screenshots, logs or chat.
2. Set `DHUB_RUNTIME_ORIGIN` to `https://symbrel.com`, `DHUB_PROJECT` to the project slug and load `DHUB_AGENT_TOKEN` through your private environment or secret manager. Run `symbrel-verify langgraph --task-id T-123` or `symbrel-verify crewai --task-id T-123`, using the actual task ID. The verifier emits only a result, revision, object count and gate status. It does not settle decisions or execute an external action.
3. Verify that an intentionally stale disposable task blocks the preview, and that a revoked test connection cannot read context. Using dedicated test projects, verify cross-project denial and recovery after reconnection. Never test another customer's workspace.
4. Exercise Codex in a trusted disposable project: install from the repository marketplace, authorize the project and call the connection/context tools. Record the observed scope, revision and tool permissions without sharing decision values.
5. Record verified release evidence and owner review in Symbrel. Do not equate public DNS or synthetic CI with live provider authorization.

## PyPI release

Version 0.1.0 was published this way. For a new project, configure a pending trusted publisher in your own PyPI account (https://pypi.org/manage/account/publishing/): project `symbrel-integrations`, owner `empiresumo`, repository `symbrel-integrations`, workflow `python-release.yml`, environment `pypi`. Restrict the GitHub environment to protected `main` and require owner review. No PyPI API token is needed. A pending publisher does not reserve the project name.

Build-only CI produces the wheel and source distribution, checks metadata and verifies the installed command fails safely without credentials. After live review and exact-revision CI pass, manually run the Python integration release workflow on main with both publication and live-review inputs enabled. Verify the resulting PyPI project and fresh install independently before updating install instructions. Do not publish from an unverified branch; never include private core code or decision records.
