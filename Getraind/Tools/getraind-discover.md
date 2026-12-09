---
metadata:
  type: tool
  slug: getraind-discover
  name: "Platform Endpoint Discovery"
  version: "1.0.0"
  description: >
    Finds what the signed-in user may do on the platform. Returns the matching REST
    endpoints (method, path, parameters) and platform tasks, built live from the portal's
    own API definition and filtered to what both the user and the AI agent role allow.
  author: getraind
  tags: [platform, discovery, rest, rbac]

spec:
  callable:
    type: portal_catalog
    endpoint: "/api/agent/catalog"
    method: GET
    auth: delegated agent session (acts as the chat user)
  schema:
    inputs:
      query: {type: string, required: false, description: "keyword, e.g. tenant, sap user, datacenter, python"}
      group: {type: string, required: false, description: "API area: tenants, users, groups, roles, sap, db, datacenter, catalog, finance, email, blogs, servicedesk"}
    outputs:
      endpoints: "list of METHOD path - summary | query: ... | body: ... ('*' = required)"
  governance:
    sensitive: false
    note: "technical output is for the agent only; it is never shown to end users"

usage:
  when_to_use:
    - Before the first call to the API tool for a new kind of request
  not_for:
    - Looking up names of systems, tenants or users (list them with the API tool instead)
---

## Platform Endpoint Discovery

New endpoints appear automatically; nothing is hardcoded. A user who lacks a permission
simply never sees that endpoint listed. Use at most twice per task.
