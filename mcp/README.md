# MCP Registry
This is publication metadata, not proof of listing. Before publication, verify the live OAuth discovery, authenticated initialize/list/call, project isolation, revocation and schema with the official mcp-publisher CLI. Use domain-based authentication for com.symbrel/decisions. An authorized domain owner must verify namespace ownership. Publish only after checks pass:
```sh
cd mcp
mcp-publisher login dns --help
mcp-publisher publish
```
Follow the current [official publishing guide](https://modelcontextprotocol.io/registry/quickstart) and [authentication guide](https://modelcontextprotocol.io/registry/authentication). Never include a private token in server.json. Verify the resulting registry record and link independently.


## Domain-owner verification and controlled publishing

The server name `com.symbrel/decisions` requires proof of control of the apex domain, not a GitHub access token. Do not substitute an unrelated namespace. Follow the [official domain authentication guide](https://modelcontextprotocol.io/registry/authentication).

1. On a trusted owner-controlled machine, generate an Ed25519 publishing key using OpenSSL 3. Keep the private key in a dedicated password manager or secret store. Do not commit it, upload it to chat, or print it to logs.
2. In your DNS provider, append the public TXT proof `v=MCPv1; k=ed25519; p=PUBLIC_KEY_BASE64` to the apex of symbrel.com. Do not replace SPF, DKIM, domain verification or any existing DNS record. Verify propagation.
3. For CI publishing, configure a GitHub **protected environment** named `mcp-registry-publish`, restrict deployments to the protected main branch, require an owner reviewer, and set its environment secret `MCP_PRIVATE_KEY` to the raw Ed25519 signing key expressed as lowercase hex. Do NOT use a repository-wide secret. If protection is unavailable, perform publication on the owner-controlled machine instead.
4. Trigger the manual `MCP Registry controlled publishing` workflow with publish=false for domain authentication only. Only after the agreed live authorization, security/privacy checks and compatibility checks succeed, run it with publish=true and security_review_complete=true. Verify the record on the official registry.

The workflow checks successful CI for its exact commit and does not publish on pushes or pull requests. A successful JSON schema check is not a registry listing. No access token, decision snapshot, or signing key belongs in this repository.
