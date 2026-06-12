# What is AI Governance?

**AI Governance** is the framework of rules, processes, and oversight mechanisms that ensure AI systems are built and operated responsibly, transparently, and in alignment with your organisation's values.

It's not a single rule — it's the *system* that decides who can build agents, how they're approved, how performance is monitored, and what happens when something goes wrong.

---

## Why does governance matter?

As AI agents gain more access to systems and data, the potential impact of mistakes or misuse grows. Governance answers questions like:

- Who is responsible if an agent makes a wrong decision?
- How do we know the agent is still performing well 6 months later?
- Can we audit what the agent did and why?
- Who approved this agent to access the finance system?
- How do we retire an agent safely?

Without governance, AI systems become ungoverned infrastructure — fast to build, slow to debug, impossible to audit.

---

## Core elements of AI governance

**Accountability** — Every agent has a named owner. If it behaves unexpectedly, someone is responsible.

**Transparency** — Every agent run is logged: what was asked, what tools were called, what was answered, and how long it took.

**Fairness** — Agents should not discriminate or produce systematically biased outputs for different groups of users.

**Risk management** — High-risk agents (those that send emails, modify records, or trigger workflows) require additional review before deployment.

**Auditability** — Regulators and internal auditors can trace any agent decision back to its inputs and reasoning.

---

## Governance levels

**Light governance** — suitable for internal productivity agents (no sensitive data, no write access). Requires: named owner, basic logging.

**Standard governance** — for agents that access business data. Requires: owner, logging, quarterly review, guardrails.

**Strict governance** — for agents handling sensitive data, taking consequential actions, or facing regulatory scrutiny. Requires: full audit trail, human-in-the-loop for high-risk decisions, regular bias testing, formal approval process.

---

## When to apply governance

- Before going to production with any agent
- When adding new tools or data sources to an existing agent
- After any significant model change (new LLM version)
- On a regular review schedule (quarterly recommended)
- After an incident or unexpected agent behavior

---

## Governance here

The Governance items below define the organisation-level rules for how agents in this workspace are built and operated. Platform governance applies to all agents automatically.
