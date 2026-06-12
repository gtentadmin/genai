# What are Prompts?

A **prompt** is the text you give to an AI model to guide its response. In the context of AI agents, prompts do much more than ask a question — they define the agent's entire identity, capabilities, and constraints.

Saving prompts here means you can reuse, version, and share them across agents and conversations without writing them again from scratch.

---

## Types of prompts

**System prompt** — The foundational instructions given to the LLM before any user message. Defines role, persona, rules, output format, and tool usage guidance. This is the most powerful lever you have.

```
You are a SAP Basis expert assistant. Your job is to help users 
troubleshoot SAP system issues. Always ask for the SID and system 
number before making any RFC calls. Never expose passwords.
```

**User prompt template** — A reusable starter message for common tasks. Users fill in the blanks.

```
Analyse the performance of SAP system {{SID}} over the last {{hours}} hours 
and identify the top 5 bottlenecks.
```

**Few-shot examples** — Example input/output pairs included in the system prompt to teach the model the exact output format you expect.

**Chain-of-thought prompts** — Prompts that instruct the model to reason step-by-step before answering. Dramatically improves accuracy for complex tasks.

---

## What makes a good system prompt?

**Role** — Tell the model who it is.
> "You are a senior SAP Basis administrator..."

**Scope** — Tell it what it should and should not do.
> "Only answer questions about SAP Basis. For HR questions, redirect to the HR bot."

**Tone** — Define the communication style.
> "Be concise and technical. Use bullet points. Avoid jargon for non-technical users."

**Format** — Specify the output structure.
> "Always respond in this format: **Finding:** ... **Root cause:** ... **Recommended action:** ..."

**Constraints** — Add safety rules.
> "Never suggest running commands in production without explicit user confirmation."

---

## Prompt engineering tips

- **Be specific**: vague prompts produce vague outputs
- **Use examples**: show the model what good looks like
- **Add negative examples**: tell it what NOT to do
- **Iterate**: test with edge cases, not just the happy path
- **Version your prompts**: small changes can have big effects — keep a history

---

## Saving prompts here

When you save a prompt here, you can:

- Reuse it across multiple agents
- Share it with your team (platform prompts are visible to all users)
- Fork and personalise a platform prompt without editing the original
- Reference it by name in Designer Studio

---

## Platform vs personal prompts

**Platform prompts** (Getraind) — Battle-tested, reviewed prompts for common use cases. Use these as your starting point.

**Your prompts** — Prompts you've created or forked. Private to your account unless promoted to platform level.
