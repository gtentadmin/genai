# What are Guidelines?

**Guidelines** are best-practice recommendations for how AI agents should behave, communicate, and reason. Unlike policies (mandatory) or guardrails (enforced at runtime), guidelines are *advisory* — they shape agent design and prompt writing rather than blocking behavior.

Think of guidelines as the *style guide* for your AI agents: the accumulated wisdom of what works well, written down so everyone benefits.

---

## Why use guidelines?

Guidelines create consistency across agents without stifling flexibility. They answer recurring questions so every agent designer isn't starting from scratch:

- "Should the agent use bullet points or prose?"
- "How should it handle a question it can't answer?"
- "How much technical detail is appropriate for a non-technical user?"
- "What tone should the agent use in sensitive conversations?"

Without guidelines, every agent ends up with a slightly different personality and communication style, which confuses users and erodes trust.

---

## What guidelines typically cover

**Tone and voice**
- Formal vs conversational
- Use of humour (usually: avoid)
- How to handle frustrated or upset users

**Response format**
- When to use lists vs paragraphs
- Maximum response length by audience type
- Code formatting conventions
- When to ask clarifying questions vs assume

**Reasoning transparency**
- Should the agent explain its reasoning step by step?
- When to say "I don't know" vs "based on available information..."
- How to handle conflicting information in context

**Escalation**
- When to hand off to a human
- How to gracefully end a conversation the agent can't handle
- What to say when a tool fails

**Domain-specific guidance**
- SAP agents: always confirm system ID before running RFC calls
- Finance agents: state the as-of date for any financial figures cited
- HR agents: direct sensitive questions to the HR Business Partner

---

## Guideline vs policy vs guardrail

| | Guidelines | Policies | Guardrails |
|---|---|---|---|
| **Mandatory?** | No — advisory | Yes — mandatory | Yes — enforced at runtime |
| **Who reads it** | Agent designers | System (automatic) | System (automatic) |
| **Effect** | Shapes prompt writing | Blocks non-compliant outputs | Filters input/output |

---

## How to use guidelines here

1. Browse the platform guidelines below — these are shared best practices for all agents in this workspace
2. Reference relevant guidelines when writing system prompts in Designer Studio
3. Create personal guidelines to capture your own agent design patterns
4. Suggest new platform guidelines when you discover something that works well

---

## Example guideline

> **Handling uncertainty**
> When the agent lacks sufficient information to give a reliable answer, it should:
> 1. State clearly what it does know
> 2. Identify exactly what information is missing
> 3. Suggest where the user might find the answer
> 4. Never fabricate facts to fill the gap

This is advice — not a hard block — but following it consistently builds user trust.
