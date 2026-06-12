---
metadata:
  type: policy
  slug: data-residency
  name: "Data Residency & External Transmission"
  version: "1.0.0"
  description: >
    Defines which data categories may be transmitted to external AI providers
    (NVIDIA NIM, Anthropic, OpenAI, Google) versus which must stay on-premise
    (GTLLM via NATS). Enforces data classification before LLM routing decisions.
  author: getraind
  tags: [data-residency, privacy, gdpr, compliance, llm-routing, on-premise]

spec:
  # ── Data classification ────────────────────────────────────────────────────
  classifications:
    - id: public
      description: "Non-sensitive, publicly available, or anonymised data"
      allowed_providers: [nvidia, anthropic, openai, google, nats_ollama]
      examples:
        - General IT how-to questions
        - Platform documentation queries
        - Code generation from public libraries

    - id: internal
      description: "Internal business data: tenant names, group names, role names, VM names"
      allowed_providers: [nvidia, anthropic, openai, google, nats_ollama]
      # These are identifiers, not content — acceptable for cloud LLMs under DPA
      examples:
        - "List VMs in datacenter X"
        - "Create tenant Acme"

    - id: restricted
      description: >
        Sensitive operational data: usernames, email addresses, IP addresses,
        SAP credentials, connection strings, passwords, and user message content
        that may contain personal or business-confidential information.
      allowed_providers: [nats_ollama]    # on-premise only
      disallowed_providers: [nvidia, anthropic, openai, google]
      examples:
        - User email addresses retrieved from Keycloak
        - SAP OS credentials from SID documents
        - vCenter passwords from DataCenter records
        - MongoDB connection strings

    - id: confidential
      description: >
        Highly sensitive: financial records, HR data, legal documents, SAP
        payroll or FI/CO data retrieved via RFC, and any data explicitly
        marked confidential by the tenant admin.
      allowed_providers: [nats_ollama]
      disallowed_providers: [nvidia, anthropic, openai, google]
      on_attempted_violation:
        action: block
        notify_admin: true
        log_level: error

  # ── Routing enforcement ────────────────────────────────────────────────────
  enforcement:
    mode: classify_then_route       # classify context before sending to LLM
    # The LLM gateway (gateway/router.py) checks this policy before selecting a provider.
    # If the context (system prompt + user message + tool results) contains
    # restricted/confidential data, the gateway must route to nats_ollama.
    classify_using: regex           # regex | llm | both
    # Regex markers that trigger restricted/confidential classification:
    restricted_markers:
      - '@'                          # email address in context
      - 'password'
      - 'passwd'
      - 'saposuser'
      - 'saposuserpassword'
      - 'IBAN'
      - 'credit.?card'
    confidential_markers:
      - 'payroll'
      - 'salary'
      - 'HR data'
      - 'personnel'
      - 'BAPI_EMPLOYEE'
      - 'BAPI_PAYROLL'

  # ── Logging ───────────────────────────────────────────────────────────────
  logging:
    log_classification_decision: true
    log_level: debug
    log_on_restricted_route: info   # info when correctly routing restricted data to on-prem
    log_on_violation_attempt: error # error when cloud routing was attempted with restricted data

  applies_to_agents: "*"

usage:
  wiring: |
    The LLMGateway (gateway/router.py) consults this policy before selecting
    a provider chain. If restricted or confidential markers are found in the
    context string, the router skips cloud providers and goes directly to
    the NATS/Ollama chain.
---

## Data Residency & External Transmission Policy

Controls which data can leave the on-premise environment and be sent to
cloud LLM providers (NVIDIA NIM, Anthropic, OpenAI, Google).

### Classification Ladder

```
Public ───────── All providers OK
Internal ──────── All providers OK (identifiers, not content)
Restricted ────── On-premise (GTLLM) only  ← SAP creds, emails, IPs
Confidential ──── On-premise (GTLLM) only  ← Payroll, HR, FI/CO data
```

### How Routing Works

Before sending a request to the LLM gateway, the context (system prompt +
user message + all tool results concatenated) is scanned for restricted
markers. If any are found, the gateway skips the cloud provider tier and
routes directly to NATS → GTLLM (Ollama).

```
classify(context)
    │
    ├── public / internal → cloud providers (NVIDIA → Anthropic → OpenAI → ...)
    └── restricted / confidential → NATS → GTLLM (on-premise only)
```

### GDPR / Privacy Note

Even for `internal` data sent to cloud providers, Getraind's contracts with
cloud LLM vendors must include a Data Processing Agreement (DPA) with:
- Zero data retention for inference requests
- No model training on customer data
- Data locality in the agreed region (EU/US)

Contact your legal team before enabling cloud providers in production.
