# MCP Registry
This is publication metadata, not proof of listing. Before publication, verify the live OAuth discovery, authenticated initialize/list/call, project isolation, revocation and schema with the official mcp-publisher CLI. Use domain-based authentication for com.symbrel/decisions. An authorized domain owner must verify namespace ownership. Publish only after checks pass:
```sh
cd mcp
mcp-publisher login dns --help
mcp-publisher publish
```
Follow the current [official publishing guide](https://modelcontextprotocol.io/registry/quickstart) and [authentication guide](https://modelcontextprotocol.io/registry/authentication). Never include a private token in server.json. Verify the resulting registry record and link independently.
