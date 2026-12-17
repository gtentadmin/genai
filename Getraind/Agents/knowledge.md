# What is an AI Agent?

An **AI agent** is a program that uses a Large Language Model (LLM) as its reasoning engine to autonomously plan, make decisions, and take actions — including calling external tools — in order to accomplish a goal.

Unlike a simple chatbot that just responds to questions, an agent can:

- Break a complex goal into steps and execute them in sequence
- Call tools (APIs, databases, shell commands, SAP RFC calls) mid-conversation
- Adapt its plan when a tool fails or returns unexpected results
- Loop, retry, and ask clarifying questions before proceeding

---

## The anatomy of an agent

**System prompt** — Instructions that define the agent's role, personality, constraints, and output format. Written by you in Designer Studio.

**LLM** — The reasoning engine. Decides what to do next based on the conversation history and the system prompt. Options: Gemini Flash, GPT-4o, Claude Haiku, Llama 3, and more.

**Tools** — Functions the agent can call. Each tool has a name, description, and input schema. The LLM decides when and how to call them.

**Persona** — The name and role a platform agent introduces itself with, for example "Orbis, Getraind Support Agent". It is set in the agent's definition (`spec.persona` with `name` and `role`), so renaming an agent is an edit of that file in the Hub. The agent also signs what it writes for others to read, such as service desk comments and emails: "Written by Orbis. Getraind Support Agent."

**Memory** — Short-term: the conversation context window. Long-term: vector database (RAG) for retrieval across sessions.

**Graph / workflow** — Optional. For complex agents, the reasoning is structured as a directed graph of nodes (Planner → Executor → Reviewer) rather than a single LLM loop.

---

## Agent vs chatbot vs workflow

| | Chatbot | Agent | Workflow |
|---|---|---|---|
| **Decision maker** | LLM | LLM | Human-designed rules |
| **Can use tools** | Sometimes | Yes — autonomously | Yes — fixed sequence |
| **Adapts at runtime** | No | Yes | No |
| **Predictable** | High | Medium | High |
| **Best for** | Q&A, info retrieval | Open-ended tasks | Repeatable processes |

---

## Types of agents in this platform

**Single-node agent** — One LLM, one loop, one or more tools. Good for most use cases. Example: SAP Assistant that answers questions and can look up user data.

**Multi-node agent (graph)** — Multiple LLM nodes with different roles (Planner, Executor, Critic). Good for complex, multi-step tasks. Example: Code Review Agent that plans, generates, then self-reviews.

**Specialist agent** — Domain-specific agent pre-loaded with knowledge, tools, and guardrails for a particular area (SAP, finance, HR).

---

## When should I build an agent?

Build an agent when:

- The task requires multiple steps or decisions that depend on previous results
- You want the AI to use tools (search, query, execute) rather than just answer from memory
- The exact steps can't be hardcoded because they vary by situation
- You want a reusable capability that any user can invoke

Use a simple prompt (no agent) when:
- The task is a single-turn question/answer
- No tool access is needed
- Speed and cost are the top priority

---

## Building agents here

1. Go to **Designer Studio** → describe what you want the agent to do
2. The studio will suggest an LLM, tools, and system prompt
3. Add guardrails from the Settings tab to protect the agent
4. Test in the chat panel, then save to "Your Agents"
5. Platform agents appear here in the **Hub** and are available to all users
