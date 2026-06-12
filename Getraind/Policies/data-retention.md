---
metadata:
  type: policy
  slug: data-retention
  name: "Data Retention & Auto-Deletion"
  version: "1.0.0"
  description: >
    Defines how long each category of AI-generated data is kept in MongoDB
    before automatic deletion. Sets TTL indexes on ChatHistory, Traces,
    ExactCache, SemanticCache, and NodeOutputCache collections.
  author: getraind
  tags: [retention, ttl, gdpr, compliance, mongodb, cleanup, data-lifecycle]

spec:
  # ── Retention periods by collection ───────────────────────────────────────
  collections:
    ChatHistory:
      retain_days: 90
      rationale: >
        Conversation records are needed for debugging and user-facing history.
        90 days balances utility with GDPR's data minimisation principle.
      # Exceptions: records flagged with governance_events (HITL approvals)
      # are retained for the longer audit period defined in the Governance primitive.
      exception_field: "governance_events"
      exception_retain_days: 365

    Traces:
      retain_days: 30
      rationale: >
        Trace records (per-node latency, token usage, tool timings) are primarily
        used for debugging and performance analysis. 30 days is sufficient.
      exception_field: "error_info"
      exception_retain_days: 90    # retain error traces longer for post-mortem analysis

    ExactCache:
      retain_days: 7
      rationale: >
        Exact-match cache entries are keyed on the full prompt string.
        Stale entries degrade response quality; 7-day TTL keeps the cache fresh.

    SemanticCache:
      retain_days: 14
      rationale: >
        Semantic cache entries (vector-matched prompts) are more expensive
        to compute than exact-match entries; 14 days balances hit rate vs staleness.

    NodeOutputCache:
      retain_days: 1
      rationale: >
        Per-node output cache is used within a single workflow run. Daily
        expiry prevents stale intermediate results from polluting subsequent runs.

    MCPConnections:
      retain_days: 0              # never auto-delete: connections are user-managed
      manual_deletion_only: true

  # ── TTL index enforcement ──────────────────────────────────────────────────
  ttl_implementation:
    field: "created_at"           # TTL index on this timestamp field
    # MongoDB TTL indexes are set in db/collections.py -> init_collections().
    # This policy documents the intended values; actual enforcement is in code.
    enforce_on_startup: true      # verify/create TTL indexes when GTAIF starts

  # ── User-initiated deletion ────────────────────────────────────────────────
  user_deletion:
    enabled: true
    endpoint: "DELETE /api/studio/conversations/{session_id}"
    # Users can delete their own conversations; admins can delete any user's data.
    scope: own_data_only          # non-admins can only delete their own records
    cascade:
      - ChatHistory               # delete conversation messages
      - Traces                    # delete associated trace records
      # Does NOT cascade to: ExactCache, SemanticCache (shared, anonymous keys)

  # ── Right to erasure (GDPR Article 17) ────────────────────────────────────
  gdpr_erasure:
    enabled: true
    # Full data wipe for a user across all collections when account is deleted.
    trigger: "user deletion event from Keycloak webhook"
    collections_to_purge:
      - ChatHistory               # {username: target_user}
      - Traces                    # {username: target_user}
      - MCPConnections            # {username: target_user}
    # Note: cached data (Exact/Semantic/NodeOutput) uses anonymous keys; no PII stored.
    notification:
      log_erasure: true
      confirm_to_admin: true

  applies_to_agents: "*"         # policy applies platform-wide, not per-agent

usage:
  wiring: |
    init_collections() in db/__init__.py creates TTL indexes using the values
    defined here. A future migration tool (db/migrate.py) will read this
    policy and reconcile actual index TTLs against declared values.
---

## Data Retention & Auto-Deletion Policy

Defines the data lifecycle for all AI-generated runtime data in MongoDB.

### Retention Summary

| Collection | Retain | Exception |
|---|---|---|
| ChatHistory | 90 days | Governance-flagged records: 365 days |
| Traces | 30 days | Error traces: 90 days |
| ExactCache | 7 days | — |
| SemanticCache | 14 days | — |
| NodeOutputCache | 1 day | — |
| MCPConnections | Never | Manual deletion only |

### How TTLs Are Enforced

MongoDB TTL indexes fire approximately once per minute. Once the `created_at`
timestamp on a document exceeds the TTL threshold, MongoDB deletes it
automatically at the next TTL scan.

TTL indexes are created (or updated) by `init_collections()` at container
startup. Changes to this policy document become effective on the next
GTAIF container restart.

### GDPR Notes

The 90-day ChatHistory retention satisfies most enterprise compliance
requirements while respecting data minimisation. Adjust to 30 days for
stricter GDPR environments or 365 days if your audit requirements demand
longer conversation retention.

Right to Erasure (GDPR Art. 17) is handled by a user-deletion event from
Keycloak. Implement the Keycloak webhook → portal event handler to trigger
the cascade purge.
