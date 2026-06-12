# What are Guardrails?

**Guardrails** are safety rules that wrap around your AI agent to control what it can say, do, or respond to. They act as a protective boundary — ensuring the agent stays on-topic, behaves safely, and never produces harmful or undesirable output.

Think of guardrails as the *fence* around the agent's behavior — they don't change what the agent knows, but they enforce what it's allowed to do.

---

## Why are guardrails important?

Without guardrails, a language model can:

- Produce off-topic or irrelevant responses
- Leak sensitive information it has seen in context
- Generate harmful, biased, or legally risky content
- Be manipulated via prompt injection attacks
- Take destructive actions if it has tool access

Guardrails prevent all of these at the system level, so individual agent designers don't have to think about every edge case.

---

## Types of guardrails

**Input guardrails** — inspect the user's message *before* it reaches the agent:
- Block jailbreak attempts
- Filter profanity or harassment
- Detect prompt injection
- Enforce topic restrictions ("only answer SAP questions")

**Output guardrails** — inspect the agent's response *before* it's sent to the user:
- Block PII (email, phone, SSN) from leaking
- Detect hallucinations or low-confidence answers
- Enforce format requirements (e.g. must be valid JSON)
- Block competitor mentions

---

## When should I add a guardrail?

- Your agent handles sensitive data (HR, finance, medical)
- The agent is public-facing or used by non-technical staff
- You need regulatory compliance (GDPR, HIPAA, SOC2)
- The agent has write-access tools (send email, modify database)
- You've seen prompt injection attempts in testing

---

## How guardrails work here

1. Platform guardrails (listed below) apply to *all agents* in this workspace automatically
2. You can create personal guardrails that apply only to your agents
3. When an agent runs, guardrails execute in order — any block stops the chain
4. Blocked inputs return a safe fallback message; the agent never sees the original

---

## Good to know

- Guardrails run *outside* the LLM — they use regex, classifiers, or separate LLM calls
- Fast guardrails (regex, keyword) add <1ms latency
- LLM-based guardrails add ~200-500ms but are far more accurate
- The right combination is: fast rules first, LLM guardrail as fallback
