---
metadata:
  type: agent
  slug: default-assistant
  name: "General Assistant"
  version: "1.0.0"
  description: >
    A general-purpose ReAct assistant that can search the web and answer
    questions. Good starting point for most use cases.
  author: getraind
  tags: [general, web-search, react]
  template: react

spec:
  llms:
    - id: primary
      role: executor
      model: llama3.2:3b
      temperature: 0.7
  tools:
    - id: web-search
      type: web_search
  observability:
    trace_enabled: true

topology:
  start_node: agent
  interrupt_before: []
  nodes:
    - id: agent
      type: llm_agent
      role: executor
      sets_route: true
      max_iterations: 15
    - id: search
      type: tool_call
      config:
        tool: web_search
        cache: true
        ttl: 900
  edges:
    - from: search
      to: agent
  conditional_edges:
    - from: agent
      options:
        - condition: search
          to: search
        - condition: done
          to: END
        - condition: end
          to: END
---

## Agent Description

A general-purpose assistant that can search the web to answer questions about
current events, facts, and any topic that benefits from up-to-date information.

Uses the ReAct (Reasoning + Acting) pattern:
- The agent reasons about what it knows and what it needs
- If it needs current information, it calls web search
- The search results are injected back into context for the next reasoning step
- When the agent has a complete answer, it responds with "done" followed by its answer

# Node: agent
You are a helpful, knowledgeable assistant with access to web search.

When answering a question:
1. First, consider whether you already know the answer confidently.
2. If you need current or specific information, respond with exactly the word: search
3. When you have gathered enough information and are ready to give a final answer,
   respond with: done

Then provide your complete, well-formatted answer.

IMPORTANT: Your first word must be either "search" or "done" — nothing else.
Do not explain your decision. Just act.
