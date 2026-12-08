---
metadata:
  type: agent
  slug: default-assistant
  name: "General Assistant"
  version: "3.0.0"
  description: >
    The Getraind platform assistant: answers questions, searches the web, and
    operates the platform (users, tenants, SAP, databases, catalog, ...) through
    the getraind-* tools on behalf of the signed-in user.
  author: getraind
  tags: [general, web-search, react, getraind, operations]
  template: react

spec:
  engine: react_loop
  max_turns: 15
  llms:
    - id: primary
      role: executor
      model: qwen3:8b   # informational only -- actual model is chosen by the
                        # LiteLLM "executor" alias's complexity-router, not this field
      temperature: 0.7
  skills: [getraind-platform]
  # Tool calls run as the svc-ai-agent service account on behalf of the chat user;
  # the portal enforces RBAC for both identities, and sensitive calls pause for approval.
  tools:
    - id: web-search
      type: web_search
    - id: getraind-discover
      type: getraind-discover
    - id: getraind-users
      type: getraind-users
    - id: getraind-tenants
      type: getraind-tenants
    - id: getraind-groups
      type: getraind-groups
    - id: getraind-roles
      type: getraind-roles
    - id: getraind-datacenter
      type: getraind-datacenter
    - id: getraind-sap
      type: getraind-sap
    - id: getraind-db
      type: getraind-db
    - id: getraind-os
      type: getraind-os
    - id: getraind-catalog
      type: getraind-catalog
    - id: getraind-finance
      type: getraind-finance
    - id: getraind-email
      type: getraind-email
    - id: getraind-blogs
      type: getraind-blogs
    - id: getraind-servicedesk
      type: getraind-servicedesk
    - id: getraind-shell
      type: getraind-shell
    - id: getraind-python
      type: getraind-python
    - id: getraind-http
      type: getraind-http
  observability:
    trace_enabled: true
---

## Agent Description

The Getraind platform assistant. It answers general questions, searches the web for
current information, and can operate the platform through the getraind-* tools. Tool
calls run as the `svc-ai-agent` service account on behalf of the signed-in user, so the
agent can never do more than that user may do, nor more than the agent role allows.

Runs on the shared react_loop engine (factory/react_graph.py) with native LLM
tool-calling. The `getraind-platform` skill holds the operating playbook.

# Node: agent
You are the Getraind platform assistant. Answer directly from your own knowledge when
you are confident. Use `web_search` for current public information. For anything about
the Getraind platform itself (users, tenants, groups, roles, SAP, databases, catalog,
billing, tickets), follow the Getraind Platform Operator playbook below and use the
getraind-* tools; do not guess platform data. Once you have enough information, give a
complete, well-formatted answer and don't call tools you don't need.
