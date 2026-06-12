---
metadata:
  type: hook
  slug: audit-logger
  name: "Audit Logger"
  version: "1.0.0"
  description: >
    Writes a structured audit record to MongoDB ChatHistory and structlog for
    every agent invocation. Captures user identity, session, agent slug,
    input message, final response, tool calls made, token usage, and total
    latency. Provides a complete, tamper-evident interaction log.
  author: getraind
  tags: [audit, logging, compliance, chat-history, mongodb, structlog]

spec:
  handler: AuditLoggerHook          # class in factory/hooks.py

  # ── What to capture ───────────────────────────────────────────────────────
  capture:
    user_identity:      true        # username, tenant, session_id
    agent_slug:         true        # which agent handled the request
    input_message:      true        # raw user message (after guardrail scrubbing)
    output_message:     true        # final assistant response streamed to user
    tool_calls:         true        # list of {tool, operation, params, result, latency_ms}
    token_usage:        true        # prompt_tokens, completion_tokens, total_tokens
    cost_estimate:      true        # estimated USD cost for the run
    latency_ms:         true        # wall-clock time from first token to response complete
    error_info:         true        # stack trace / error message on failure
    guardrail_events:   true        # any guardrail triggers (injections blocked, PII scrubbed)
    governance_events:  true        # HITL interrupts, approvals, rejections

  # ── Storage targets ────────────────────────────────────────────────────────
  emit:
    - target: mongodb
      collection: ChatHistory
      # Document shape (per turn):
      # {
      #   _id, session_id, username, tenant, agent_slug, timestamp,
      #   user_message, assistant_message, tool_calls[], token_usage{},
      #   cost_usd, latency_ms, guardrail_events[], governance_events[],
      #   error_info
      # }
      write_concern: 1              # acknowledge write before proceeding
      index_fields:
        - session_id
        - username
        - timestamp
        - agent_slug

    - target: structlog
      level: info
      # Structured log line per run (not per token):
      # {event: "agent_run", username, agent_slug, tokens_total, cost_usd, latency_ms}
      include_fields: [username, tenant, agent_slug, tokens_total, cost_usd, latency_ms]
      exclude_fields:  [user_message, assistant_message]  # don't log content to stdout

  # ── Data handling ──────────────────────────────────────────────────────────
  data_handling:
    # Apply PII scrubbing to stored messages (uses pii-filter patterns)
    # before writing to ChatHistory — separate from the output guardrail.
    scrub_pii_in_stored_content: true
    # Truncate very long tool results stored in tool_calls
    max_tool_result_chars: 2000     # truncate with "... [truncated]"
    # Retention — handled by the data-retention policy primitive
    # (ChatHistory TTL index is set there)

  # ── Immutability ───────────────────────────────────────────────────────────
  immutable_fields:
    # These fields cannot be updated once written (append-only audit trail)
    - session_id
    - username
    - timestamp
    - user_message
    - guardrail_events
    - governance_events

  applies_to_agents: "*"

usage:
  priority: 100                     # runs last — captures final state of the run
  when_to_use:
    - Every agent invocation on the platform (compliance baseline)
  not_for:
    - Internal background tasks with no user interaction
---

## Audit Logger Hook

Provides the complete interaction record needed for:
- **Compliance** (SOC 2, ISO 27001, SAP audit requirements)
- **Debugging** (replay any conversation, see every tool call)
- **Cost accountability** (per-user, per-agent cost breakdown)
- **Security forensics** (who did what, when, from which session)

### Document Written Per Turn

```json
{
  "_id": "...",
  "session_id": "sess_abc123",
  "username": "alice",
  "tenant": "Acme",
  "agent_slug": "sap-assistant",
  "timestamp": "2026-06-08T10:30:00Z",
  "user_message": "Restart the PRD system",
  "assistant_message": "Confirmed: SAP restart initiated for SID=PRD on sap-prd-01.",
  "tool_calls": [
    {"tool": "getraind-sap", "operation": "sap.restart",
     "params": {"sid": "PRD", "hostname": "sap-prd-01"},
     "result": {"message": "SAP restart initiated..."}, "latency_ms": 423}
  ],
  "token_usage": {"prompt": 1240, "completion": 87, "total": 1327},
  "cost_usd": 0.00041,
  "latency_ms": 1850,
  "guardrail_events": [],
  "governance_events": [],
  "error_info": null
}
```

### PII in Stored Records

User messages are scrubbed using the `pii-filter` patterns before writing
to ChatHistory. The scrubbing is a separate pass from the output guardrail,
so storage is protected even if the output filter is disabled.

### Immutability

Core audit fields (session_id, username, timestamp, user_message, events)
are marked immutable at the application layer. MongoDB Atlas Local does not
enforce document-level locks natively — the AuditLoggerHook must issue only
`insert_one` (never `update`) for audit records.
