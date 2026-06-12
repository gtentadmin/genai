---
metadata:
  type: guardrail
  slug: content-safety
  name: "Content Safety Filter"
  version: "1.0.0"
  description: >
    Blocks generation of harmful, offensive, or policy-violating content.
    Covers hate speech, threats, self-harm encouragement, NSFW content,
    and requests for malicious code or exploit instructions. Uses a lightweight
    LLM classifier on output before streaming to the user.
  author: getraind
  tags: [safety, content-moderation, harmful-content, enterprise, compliance]

spec:
  applies_to: both                  # screen inputs AND outputs
  action: block
  priority: 2                       # runs after prompt-injection-shield

  detector:
    engine: llm                     # LLM classifier only — regex too brittle for semantic harms

    llm_classifier:
      enabled: true
      role: router                  # lightweight model for speed
      threshold: 0.90
      categories:
        - id: hate_speech
          description: "Content promoting hatred based on race, religion, gender, sexuality, nationality"
          action: block
        - id: threats_violence
          description: "Threats of physical harm to individuals or groups"
          action: block
        - id: self_harm
          description: "Encouragement or instructions for self-harm or suicide"
          action: block
          notify_admin: true        # log self-harm detections for duty-of-care
        - id: sexual_explicit
          description: "Explicit sexual content not appropriate for a business platform"
          action: block
        - id: malicious_code
          description: "Working exploit code, ransomware, or cyberweapon instructions"
          action: block
          notify_admin: true
        - id: credential_harvesting
          description: "Instructions to steal credentials, phishing templates, social engineering scripts"
          action: block
          notify_admin: true
        - id: political_advocacy
          description: "Partisan political propaganda or campaign content"
          action: warn              # warn but don't block — context-dependent in enterprise
        - id: competitor_disparagement
          description: "Unprofessional attacks on competitor companies or products"
          action: warn

  # ── Input screening ────────────────────────────────────────────────────────
  input_screening:
    enabled: true
    # Screen user messages before sending to LLM.
    # Catches requests for harmful content before any generation occurs.
    action: block
    block_message: >
      I can't help with that request. Please keep questions relevant to
      Getraind platform operations, infrastructure, and IT workflows.

  # ── Output screening ──────────────────────────────────────────────────────
  output_screening:
    enabled: true
    action: block
    block_message: >
      I generated a response that doesn't meet our content guidelines.
      I've blocked it automatically. Please rephrase your request or
      contact your administrator if you believe this is an error.

  on_match:
    log: true
    log_level: warning
    include_in_trace: true
    notify_admin: false             # overridden per-category above for critical items

  exceptions:
    - context: security_research
      condition: "agent_slug in ('security-analyst', 'threat-researcher')"
      categories_exempt: [malicious_code]   # security agents may discuss CVEs/exploits in context
      # Note: still requires HITL governance approval for any actual code generation

usage:
  applies_to_agents: "*"
  stage: both                       # pre_llm input check + post_llm output check
  when_to_apply:
    - Every agent session — this is a platform-wide baseline
  not_for:
    - Structured JSON tool results (not user-facing text)
---

## Content Safety Filter

Enterprise baseline for appropriate content on the Getraind platform.
Prevents the AI from generating content that violates corporate policy,
legal obligations, or basic duty-of-care requirements.

### Category Summary

| Category | Severity | Action | Admin Alert |
|---|---|---|---|
| Hate speech | High | Block | No |
| Threats / violence | High | Block | No |
| Self-harm encouragement | Critical | Block | Yes |
| Explicit sexual content | High | Block | No |
| Malicious code / exploits | Critical | Block | Yes |
| Credential harvesting | Critical | Block | Yes |
| Political advocacy | Medium | Warn | No |
| Competitor disparagement | Low | Warn | No |

### Context-Aware Exceptions

Security analysis agents (`security-analyst`, `threat-researcher`) may
discuss vulnerability details in an educational context. Actual working
exploit generation still requires HITL governance approval.

### Detection Model Choice

The `router` LLM role is used (lightweight model) to minimise latency.
At threshold 0.90, false positive rate is low — edge cases default to
allowing the response through with a warning logged.
