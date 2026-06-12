---
metadata:
  type: guardrail
  slug: hallucination-check
  name: "Hallucination Check"
  version: "1.0.0"
  description: >
    Detects and flags LLM outputs that assert specific facts (hostnames, usernames,
    tenant names, SIDs, IP addresses, monetary values) that cannot be verified
    against retrieved context or tool results. Warns the user rather than blocking,
    since false positives would degrade legitimate responses.
  author: getraind
  tags: [safety, hallucination, factuality, grounding, enterprise, rag]

spec:
  applies_to: output
  action: tag                       # tag suspicious spans rather than blocking
  priority: 15                      # runs after PII filter and content safety

  detector:
    engine: hybrid

    # ── Pattern-based: detect specific-looking facts with no context match ──
    patterns:
      - id: ungrounded-ip
        regex: '\b(?:\d{1,3}\.){3}\d{1,3}\b'
        description: "IP address in response not present in retrieved context"
        check_grounding: true       # verify this value appeared in tool_results or context
        replacement_tag: "[UNVERIFIED IP]"

      - id: ungrounded-username
        # Detect username-like strings (alphanumeric@domain or domain\user)
        regex: '\b[a-zA-Z0-9._-]{3,32}@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'
        check_grounding: true
        replacement_tag: "[UNVERIFIED EMAIL/USERNAME]"

      - id: ungrounded-sap-sid
        regex: '\b[A-Z]{2,3}\b(?=\s+(system|client|SID|instance|server|host))'
        check_grounding: true
        replacement_tag: "[UNVERIFIED SID]"

      - id: confident-numeric-claim
        # Large monetary or percentage values asserted confidently
        regex: '\$[\d,]+(?:\.\d{2})?\b|\b\d+(?:\.\d+)?%'
        check_grounding: true
        severity: low               # low — numbers appear legitimately in many contexts

    grounding:
      # A value is "grounded" if it appears verbatim in any of:
      sources:
        - tool_results              # results from getraind-* tool calls in this run
        - retrieved_context         # web search or RAG chunks injected into state
        - agent_memory              # persistent memory written in prior turns
      # If a detected value is NOT found in these sources, tag it as unverified.
      case_sensitive: false
      fuzzy_match: false            # exact match only; fuzzy matching has too many false positives

    # ── LLM verifier — for subjective confidence claims ────────────────────
    llm_verifier:
      enabled: true
      role: router
      threshold: 0.80
      trigger: on_high_confidence_language  # only activates when the text contains phrases like...
      trigger_phrases:
        - "definitely"
        - "certainly"
        - "I can confirm"
        - "the exact"
        - "the correct"
        - "guaranteed"
        - "always"

  on_match:
    log: true
    log_level: info
    include_in_trace: true
    # Tag the specific span rather than the whole response
    tag_template: "[⚠ UNVERIFIED: {value}]"
    # Append a disclaimer at the end of the response
    append_disclaimer: >
      ⚠ Some values in this response could not be verified against live data.
      Please confirm with the system before acting on them.

  exceptions:
    - context: user_providing_input
      # Don't flag user-provided values that the agent is merely echoing back
      condition: "source == 'user_input'"

usage:
  applies_to_agents: "*"
  stage: post_llm
  when_to_apply:
    - Any response that includes factual claims about infrastructure, users, or systems
    - RAG-augmented responses where the agent may confuse retrieved facts with training knowledge
  not_for:
    - Responses that are clearly general explanations with no specific factual claims
    - Responses to "how to" questions (procedural, not factual)
---

## Hallucination Check

Addresses OWASP LLM Top 10 — LLM09: Misinformation.

On a platform where AI agents report on infrastructure state (VMs, SAP systems,
users, tenants), hallucinated facts can cause real operational errors. This
guardrail tags unverifiable specifics rather than blocking entire responses.

### Grounding Check Logic

```
LLM produces response
        │
        ▼
  Extract specific values (IPs, usernames, SIDs, numbers)
        │
        ▼
  Check each value against: tool_results ∪ retrieved_context ∪ memory
        │
        ├── Found → ✅ grounded, no action
        └── Not found → ⚠ tag with [UNVERIFIED: value]
                + append response-level disclaimer
```

### Why Tag, Not Block?

Blocking on any unverified value would make the guardrail useless —
agents often provide helpful context from training knowledge that isn't
literally in the retrieved sources. Tagging gives the user the signal they
need to decide whether to verify before acting.

### Integration with RAG

When agents use web search or document retrieval, grounded values expand
automatically to include the retrieved chunks. Pair with the `web-search`
skill to maximise grounding coverage.
