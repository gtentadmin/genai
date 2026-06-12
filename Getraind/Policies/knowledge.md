# What are AI Policies?

**Policies** are formal, enforceable rules that govern how AI agents in your workspace behave. Unlike guidelines (which are advice), policies are *mandatory* — agents must comply with them or their outputs are blocked or escalated.

Think of policies as the *legal code* for your AI system: clear, specific, and non-negotiable.

---

## Why have policies?

Many organisations operate in regulated environments where AI behaviour isn't just a product decision — it's a compliance requirement. Policies let you encode those requirements once and have them enforced everywhere automatically.

Policies also create a shared, auditable contract between the team building agents and the stakeholders accountable for AI outcomes (legal, compliance, leadership).

---

## Common policy categories

**Data handling policies**
- "Never store user messages containing PII for more than 30 days"
- "Do not use customer data to train or fine-tune models"
- "Mask credit card numbers in all logs and outputs"

**Access control policies**
- "Only agents with the Finance role may query the payroll system"
- "SAP write operations require dual approval before execution"
- "Agents may not impersonate human employees in external communications"

**Output policies**
- "All agent responses must be in the user's detected language"
- "Financial advice outputs must include the standard disclaimer"
- "Agents must not make definitive medical diagnoses"

**Operational policies**
- "Agents must fall back to a human operator after 3 failed tool calls"
- "Production agents must pass a red-team evaluation before deployment"
- "Agent response time must not exceed 30 seconds; escalate otherwise"

---

## Policy vs guardrail vs governance

| Concept | What it is | Who defines it | Enforced how? |
|---|---|---|---|
| **Policy** | Specific mandatory rule | Organisation/compliance team | System-level enforcement |
| **Guardrail** | Safety filter on input/output | Agent designer or platform | Runtime LLM/regex check |
| **Governance** | Overall framework & oversight | Leadership/AI CoE | Process + audit |

---

## When to write a policy

- You've seen an agent produce a specific type of undesirable output more than once
- Legal or compliance has a requirement that must be enforced, not just recommended
- An incident happened and you want to prevent recurrence
- You're onboarding a new team and need to set expectations upfront

---

## Policies here

Platform policies (listed below) apply to all agents in this workspace. Personal policies apply only to agents you create.
