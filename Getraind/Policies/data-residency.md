---
metadata:
  type: policy
  slug: data-residency
  name: "Data Residency & External Transmission"
  version: "2.0.0"
  description: >
    Records where AI requests are processed and which data classes may leave the
    environment. States the current behaviour honestly and marks what is not yet enforced.
  author: getraind
  tags: [data-residency, privacy, gdpr, compliance, llm-routing]

spec:
  current_behaviour:
    routing: >
      Every request is sent to the first available provider in this order: NVIDIA NIM,
      Anthropic, Google, OpenAI, then the on-premise Ollama server. The order and models
      are set in AI Studio > Settings > Model Gateway.
    on_premise_only_components:
      - guardrail self-checks (NeMo Guardrails on the local Ollama server)
      - embeddings and the semantic cache index
    cloud_components:
      - the main chat model (all tiers)
      - the validator model
    content_sent_to_cloud_models:
      - the user's message, the agent instructions, and the results of platform lookups the agent made for that user
  safeguards_in_place:
    - credential-like fields (passwords, tokens, keys, secrets) are masked in tool results before any model sees them
    - an automatic secrets scanner runs on every request and reply
    - agents only see data the signed-in user is already allowed to see
    - replies containing e-mail addresses, card numbers or national ids are blocked by the output guardrail
  not_enforced:
    - classification-based routing (restricted or confidential data staying on-premise)
    - per-tenant "local models only" setting
  decision_required: >
    Restricted data (usernames, e-mail addresses, IP addresses, personal or business
    confidential content) currently reaches cloud providers whenever an agent looks it up.
    Either accept this under the providers' data-processing terms, or implement the
    per-tenant local-only routing before onboarding tenants with such requirements.

  classifications:
    public:       {description: "Public or anonymised",                 cloud_allowed: true}
    internal:     {description: "Names of tenants, groups, systems",   cloud_allowed: true}
    restricted:   {description: "Usernames, e-mail, IPs, credentials, personal content", cloud_allowed: false, status: not_enforced}
    confidential: {description: "Financial, HR, payroll, legal",       cloud_allowed: false, status: not_enforced}

  applies_to_agents: "*"
---

## Data Residency & External Transmission Policy

**Status: partially enforced.** The classification table is the intended standard; only the
safeguards listed under `safeguards_in_place` operate today.

### What leaves the environment today
The chat model runs at cloud providers first. Anything the agent reads for a user while
answering them (names, e-mail addresses, system names) is part of that request.

### Before production use with regulated tenants
1. Confirm a data-processing agreement with each provider: no retention of requests, no
   training on customer data, agreed region.
2. Decide whether restricted data is acceptable in cloud requests.
3. If not, add the per-tenant local-only switch (route the whole chain to the on-premise server).

Revision note (2.0): removed the retired NATS-based routing description and the claim that
the gateway classifies content before routing; neither exists.
