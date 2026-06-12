# What are Skills?

**Skills** are reusable, self-contained AI capabilities that you can plug into any agent. A skill packages together a prompt, a reasoning pattern, and optionally a set of tools — so the agent can acquire a complete capability by simply referencing the skill by name.

Think of skills as **modules** for agents: write once, use everywhere.

---

## Skill vs tool vs prompt

| | Skill | Tool | Prompt |
|---|---|---|---|
| **What it contains** | Prompt + reasoning pattern + optional tools | A callable function | Text instructions only |
| **Who executes it** | The LLM (following the skill's guidance) | The framework (deterministic code) | The LLM |
| **Reusable?** | Yes | Yes | Yes |
| **Example** | "Explain an error in plain language" | "Query SAP RFC table" | "You are a Basis expert..." |

---

## What goes inside a skill?

**Instruction** — What the agent should do when the skill is invoked.

**Examples** — Few-shot demonstrations of good input/output pairs for this specific capability.

**Tools** — Optional list of tools the skill needs to function (e.g. a "lookup SAP user" skill might require the `getraind-sap` tool).

**Activation condition** — When should the agent use this skill? Usually described in the system prompt: *"Use the sap-error-explainer skill whenever a user pastes an error code."*

---

## Why use skills?

**Consistency** — Every agent that uses the `sap-error-explainer` skill explains errors the same way, with the same format and quality.

**Maintainability** — Update the skill once, and every agent that uses it instantly improves.

**Composability** — Build complex agents by combining simple, well-tested skills.

**Speed** — New agents can inherit months of tuning without starting from scratch.

---

## Examples of skills

- **SAP error explainer** — takes an error message, returns a plain-language explanation + recommended actions
- **Change request drafter** — produces a structured SAP change request document from a bullet-point description
- **SQL to natural language** — converts a SQL query result into a readable summary
- **Code reviewer** — reviews Python code for correctness, security, and style
- **Meeting summariser** — summarises meeting transcripts into action items
- **Sentiment classifier** — classifies user messages as positive, negative, or neutral

---

## Using skills in agents

In Designer Studio, when writing the system prompt:

```
You have access to the following skills:
- sap-error-explainer: use this when the user shows you an SAP error
- change-request-drafter: use this when the user wants to create a CR
```

Or, in graph-based agents, attach a skill to a specific node so it activates at that step of the reasoning graph.

---

## Platform vs personal skills

**Platform skills** (Getraind Hub) — Reviewed and maintained skills available to all users. Fork any of these to create your own version without affecting the original.

**Your skills** — Custom skills you've built or forked. Visible only to you until promoted to platform level.
