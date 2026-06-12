---
metadata:
  type: mcp
  slug: filesystem-server
  name: "Filesystem MCP Server"
  version: "1.0.0"
  description: >
    MCP server providing filesystem read/write access for agents running inside
    the GTAIF container. Exposes tools: read_file, write_file, list_directory,
    search_files. Scoped to the /app/workspace directory by default.
  author: getraind
  tags: [mcp, filesystem, files, workspace, read, write]

spec:
  server:
    type: stdio                         # stdio | http | sse
    command: ["npx", "-y", "@modelcontextprotocol/server-filesystem"]
    args: ["/app/workspace"]
    env:
      MCP_LOG_LEVEL: "info"
    # For http/sse type, use:
    # type: http
    # url: "http://mcp-filesystem:8080"
    # auth:
    #   type: bearer
    #   token_env: MCP_FILESYSTEM_TOKEN

  tools:
    - name: read_file
      description: "Read the complete contents of a file at the given path"
      schema:
        inputs:
          path: {type: string, required: true}
        outputs:
          content: {type: string}

    - name: write_file
      description: "Write or overwrite a file at the given path"
      schema:
        inputs:
          path:    {type: string, required: true}
          content: {type: string, required: true}
        outputs:
          success: {type: boolean}

    - name: list_directory
      description: "List files and subdirectories at the given path"
      schema:
        inputs:
          path: {type: string, required: true}
        outputs:
          entries: {type: array, items: {type: string}}

    - name: search_files
      description: "Search for files matching a glob pattern under a base path"
      schema:
        inputs:
          path:    {type: string, required: true, description: "Base directory"}
          pattern: {type: string, required: true, description: "Glob pattern (e.g. '**/*.py')"}
        outputs:
          matches: {type: array, items: {type: string}}

  config:
    timeout: 30             # seconds per tool call
    retry: 2
    scope_root: /app/workspace   # tool calls outside this path are rejected
    readonly: false              # set true to disable write_file

usage:
  node_type: tool_call
  registry_key: mcp_filesystem
  when_to_use:
    - User asks to read, write, or search files in the workspace
    - User asks "show me the contents of...", "create a file...", "list files in..."
    - Agent needs to persist intermediate results to disk
  not_for:
    - Filesystem access outside /app/workspace
    - Binary file operations (images, PDFs — use a dedicated tool)
    - Database reads/writes (use MongoDB tools)
---

## Description

The Filesystem MCP Server connects via the Model Context Protocol to a local
`@modelcontextprotocol/server-filesystem` process running as a stdio subprocess.

The MCP client in GTAIF spawns the subprocess on first use and keeps it alive
for the container lifetime. All tool calls are serialized as MCP JSON-RPC
messages over stdin/stdout.

## Security

- All paths are validated against `scope_root` before execution
- Path traversal attempts (e.g. `../../etc/passwd`) are rejected by the server
- `readonly: true` disables `write_file` entirely
- The MCP subprocess runs as the same user as the GTAIF container (non-root)

## Adding MCP Tools to an Agent

Reference this server in the agent's `spec.tools` block:

```yaml
spec:
  tools:
    - id: workspace-files
      type: mcp
      server: filesystem-server      # references this MCP slug
      tool: read_file
      config:
        cache: false
```

## Container Setup

The `@modelcontextprotocol/server-filesystem` npm package must be available in
the GTAIF container. Add to `Dockerfile.portal`:

```dockerfile
RUN npm install -g @modelcontextprotocol/server-filesystem
```

Or add to `docker-compose.yml` as a separate MCP sidecar service.
