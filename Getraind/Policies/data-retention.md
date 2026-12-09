---
metadata:
  type: policy
  slug: data-retention
  name: "Data Retention & Auto-Deletion"
  version: "1.1.0"
  description: >
    Intended retention for AI-generated data, with the current enforcement status of each
    collection. Only the cache collections expire automatically today.
  author: getraind
  tags: [retention, ttl, gdpr, compliance, mongodb, cleanup, data-lifecycle]

spec:
  collections:
    ChatHistory:
      intended_days: 90
      enforced: false
    Traces:
      intended_days: 30
      error_traces_days: 90
      enforced: false
      note: "traces hold tool arguments and result previews; set a TTL before wide rollout"
    ExactCache:
      enforced: true
      ttl: "AI Studio > Settings > Model Gateway > Agent & runtime > Cache TTL (default 6 hours)"
      note: "agents with platform tools never use the cache"
    SemanticCache:
      enforced: true
      ttl: "same setting as ExactCache"
    NodeOutputCache:
      enforced: true
      ttl: "per entry (expires_at)"
    MCPConnections:
      retention: until deleted by the user

  ttl_implementation:
    field: "expires_at"
    where: "db/collections.py init_collections() creates the TTL index on startup (cache collections only)"

  applies_to_agents: "*"
---

## Data Retention & Auto-Deletion Policy

| Collection | Intended | Enforced today |
|---|---|---|
| ChatHistory | 90 days | No |
| Traces | 30 days (errors 90) | No |
| ExactCache / SemanticCache | Cache TTL setting | Yes |
| NodeOutputCache | per entry | Yes |

Open item: add TTL indexes for ChatHistory and Traces (use a dedicated timestamp field).
