# What is MCP?

**Model Context Protocol (MCP)** is an open standard that lets AI agents securely connect to external tools and data sources — like databases, APIs, local filesystems, and cloud services — without hardcoding any of that logic into the agent itself.

Think of MCP as a *universal adapter*: your agent speaks one language (MCP), and any server that also speaks MCP becomes instantly available as a capability.

---

## Why does it matter?

Traditionally, if you wanted an AI to read a file, query a database, or call an API, you had to write custom tool code for each one. With MCP:

- **No custom glue code** — the server handles the tool definition
- **Reusable across agents** — one MCP server can power many agents
- **Secure by design** — credentials never leave the server; agents only see results
- **Hot-swappable** — add or remove MCP servers without rebuilding agents

---

## When should I use MCP?

Use MCP when you need your agent to:

- Read or write files on the local filesystem
- Query a database (Postgres, MongoDB, MySQL)
- Call a third-party REST API (GitHub, Jira, Salesforce)
- Run browser automation (Playwright, Puppeteer)
- Search the web (Brave, Tavily)
- Access cloud storage (S3, Google Drive)

---

## Transport types

**stdio** — Agent launches the MCP server as a local subprocess. Best for local tools and development.

**SSE (Server-Sent Events)** — MCP server runs independently, agent connects over HTTP. Best for shared team servers and cloud deployments.

---

## Quick example

```json
{
  "name": "Filesystem MCP",
  "transport": "stdio",
  "command": "npx -y @modelcontextprotocol/server-filesystem /data"
}
```

This gives your agent the ability to list, read, and write files under `/data`.

---

## How it works here

1. Add a connection in this panel (name + transport + command/URL)
2. The connection is saved and made available to all your agents
3. When building an agent in Designer Studio, select your MCP server as a tool
4. The agent calls MCP tools automatically during reasoning

---

## Good to know

- MCP was created by Anthropic and is now community-governed
- Popular MCP servers: filesystem, Postgres, GitHub, Slack, Brave Search, Playwright
- You can build your own MCP server in Python or TypeScript in minutes
- MCP tools are called the same way as native tools — the agent doesn't know the difference
