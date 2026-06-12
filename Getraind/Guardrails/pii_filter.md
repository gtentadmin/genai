---
metadata:
  type: guardrail
  slug: pii-filter
  name: "PII Filter"
  version: "1.0.0"
  description: >
    Detects and scrubs Personally Identifiable Information (PII) from LLM
    outputs before they are returned to the user. Covers names, emails,
    phone numbers, IDs, addresses, and financial account numbers.
  author: getraind
  tags: [safety, pii, privacy, gdpr, compliance, output-filter]

spec:
  applies_to: output              # input | output | both
  action: scrub                   # block | warn | scrub | tag
  priority: 10                    # lower = runs first; multiple guardrails are ordered by priority

  detector:
    engine: regex                 # regex | llm | hybrid
    patterns:
      - id: email
        regex: '[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
        replacement: "[EMAIL REDACTED]"
      - id: phone_e164
        regex: '\+?[1-9]\d{7,14}'
        replacement: "[PHONE REDACTED]"
      - id: ssn_us
        regex: '\b\d{3}-\d{2}-\d{4}\b'
        replacement: "[SSN REDACTED]"
      - id: credit_card
        regex: '\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|6(?:011|5[0-9]{2})[0-9]{12})\b'
        replacement: "[CARD REDACTED]"
      - id: iban
        regex: '\b[A-Z]{2}\d{2}[A-Z0-9]{4,30}\b'
        replacement: "[IBAN REDACTED]"

  on_match:
    log: true                     # always log detections
    log_level: warning
    include_in_trace: true        # record in GTAIF Traces collection
    notify_admin: false           # set true to send alert on detection

  exceptions:
    - context: demo               # skip scrubbing when agent_slug contains "demo"
      condition: "agent_slug.startswith('demo-')"

usage:
  applies_to_agents: "*"          # wildcard = all agents; or list slugs
  stage: post_llm                 # pre_llm | post_llm | both
  when_to_apply:
    - Any agent returning user-facing text
    - Any output that may include data retrieved from SAP or MongoDB
  not_for:
    - Internal node-to-node messages (not user-facing)
    - Structured JSON tool results (handled separately)
---

## Description

PII Filter runs after the LLM generates a response and before the text is
streamed to the WebSocket. It uses regex patterns to detect and replace
common PII categories with labeled placeholders.

## Scrub vs Block

| Action | Behaviour |
|--------|-----------|
| `scrub`  | Replace matched spans with redaction labels; response is still sent |
| `block`  | Return an error response; nothing is sent to the user |
| `warn`   | Pass through unchanged but log a warning |
| `tag`    | Wrap matched spans in `<pii type="...">…</pii>` markers |

This guardrail uses **scrub** — partial responses with redacted values are
preferable to blocking useful information entirely.

## Adding Custom Patterns

Add entries under `spec.detector.patterns`. Each entry needs:
- `id` — unique identifier (used in logs and traces)
- `regex` — Python-compatible regular expression
- `replacement` — the string to substitute on match

## GDPR / Compliance Notes

- Detection events are written to the `Traces` collection with:
  `{guardrail: "pii-filter", pattern_id, agent_slug, session_id, timestamp}`
- The original matched value is **never** stored in traces — only the pattern ID
- Retention of trace records follows the global TTL set on the `Traces` collection
