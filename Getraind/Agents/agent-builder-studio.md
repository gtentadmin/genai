---
metadata:
  type: agent
  slug: agent-builder-studio
  name: "Getraind Agent Builder Studio"
  version: "1.0.0"
  description: >
    7-stage AI Agent Designer. Guides users through requirements, design, code,
    review, testing, evaluation, and artifact output. Reads the agent-builder-studio
    skill on first turn, then drives a structured stage-gate dialogue. Uses a
    ReAct-capable thinker to design and inspect existing primitives before generating
    the final agent artifact, which is validated by the evaluator and written to the
    primitives filesystem by the writer node.
  author: getraind
  tags: [agent-builder, designer, platform, studio]
  created_at: "2026-06-10T00:00:00Z"
  updated_at: "2026-06-10T00:00:00Z"
  template: agent_builder

spec:
  engine: topology    # this agent compiles its own topology below (the other engine is react_loop)
  llms:
    - id: primary
      role: executor      # LLMRole only has executor/validator/embedder now
      model: executor      # informational: the gateway picks the model per tier
                            # (AI Studio > Settings > Model Gateway).
      temperature: 0.3     # Lower temp for structured, rule-bound dialogue.
  tools:
    - id: filesystem
      type: filesystem
    - id: web-search
      type: web_search
  observability:
    trace_enabled: true

topology:
  start_node: memory_read
  interrupt_before: []
  nodes:
    # Runs before every user turn. Injects relevant context from SemanticMemory
    # (user preferences, proven agent patterns, past decisions) into state["context"]
    # so the architect always has access to what was learned in prior sessions.
    - id: memory_read
      type: memory_manager
      config:
        operation: inject
    # Pure conversational node — responds to the user, reads files, confirms
    # artifacts. Routing decisions are delegated to the 'router' node below.
    # load_skills injects the methodology at compile time — no first-turn
    # JSON fetch needed, so the graph reaches END on the very first turn.
    - id: architect
      type: llm_agent
      role: executor       # LLMRole only has executor/validator/embedder now
      max_iterations: 50
      prompt_path: "Getraind/Prompts/agent-builder-architect.md"
      load_skills:
        - "Getraind/Skills/agent-builder-studio.md"

    # ReAct-capable reasoning node — designs artifacts, can call tools mid-thought
    - id: thinker
      type: thinker
      role: executor
      max_iterations: 10
      prompt_path: "Getraind/Prompts/agent-builder-thinker.md"

    # Executes tool calls requested by the thinker (filesystem reads etc.)
    - id: thinker_tool
      type: portal_task

    # Self-evaluation: validates the generated artifact against a 8-point checklist
    - id: evaluator
      type: evaluator
      role: executor
      max_iterations: 5
      prompt_path: "Getraind/Prompts/agent-builder-evaluator.md"

    # Writes the approved artifact to /app/artifacts via filesystem tool
    - id: writer
      type: portal_task

    # Reads existing primitives (skills, tools, agents) to inform design
    - id: reader
      type: portal_task

    # Dedicated routing classifier — runs after every architect response.
    # Uses a tiny fast model (temperature=0, max_tokens=32). Never writes
    # conversational content — only outputs a single routing keyword.
    - id: router
      type: llm_agent
      role: executor        # LLMRole only has executor/validator/embedder now
      sets_route: true
      valid_routes: [continue, read, remember, think, done, end]
      prompt_path: "Getraind/Prompts/agent-builder-router.md"

    # Runs after evaluator approval. Consolidates the successful design session
    # into ProceduralMemory and EpisodicMemory so future agents and sessions
    # can learn from what worked: node topology choices, tool selections,
    # and user preferences discovered during the build.
    - id: memory_write
      type: memory_manager
      config:
        operation: consolidate

    # Saves a single semantic fact emitted by the architect (memory.remember JSON).
    # Reads the fact from the last message, calls semantic.remember(), then
    # routes back to architect so the conversation continues uninterrupted.
    - id: memory_save
      type: memory_manager
      config:
        operation: save_fact

  edges:
    # Memory read always routes to architect (static edge, memory_manager sets route=done)
    - from: memory_read
      to: architect
    # Every architect response flows into the router for intent classification
    - from: architect
      to: router
    # After thinker_tool fetches data → thinker continues reasoning with new context
    - from: thinker_tool
      to: thinker
    # After reader fetches a primitive → architect continues the conversation
    - from: reader
      to: architect
    # After memory_save stores the fact → architect continues the conversation
    - from: memory_save
      to: architect
    # After memory_write consolidates the session → write the artifact to disk
    - from: memory_write
      to: writer
    # After writer saves the artifact → architect confirms to the user
    - from: writer
      to: architect

  conditional_edges:
    - from: router
      options:
        # Architect responded normally — end this turn, await next user message
        - condition: continue
          to: END
        # Architect's response signals a filesystem read is needed
        - condition: read
          to: reader
        # Architect emitted a memory.remember JSON — save the fact to SemanticMemory
        - condition: remember
          to: memory_save
        # All 7 stages confirmed complete — generate the artifact
        - condition: think
          to: thinker
        # Session complete
        - condition: done
          to: END
        - condition: end
          to: END

    - from: thinker
      options:
        # Thinker needs data from a tool — portal_task executes it, then loops back
        - condition: tool_call
          to: thinker_tool
        # Thinker still reasoning — loop
        - condition: continue
          to: thinker
        # Thinker finished reasoning and has produced the artifact — evaluate it
        - condition: done
          to: evaluator
        # Thinker hit a design problem — route back to architect for clarification
        - condition: retry
          to: architect

    - from: evaluator
      options:
        # Artifact passes all checks — record the pattern to memory, then write
        - condition: approved
          to: memory_write
        # Artifact has issues — loop back to architect for redesign
        - condition: retry
          to: architect
        # Evaluator complete without artifact — end (edge case)
        - condition: done
          to: END
---

## Agent Description

The Getraind Agent Builder Studio is the platform's meta-agent — an AI that builds
other AI agents. It guides the user through a structured 7-stage methodology:

  Stage 1: Requirements  → What does the agent do? For whom? What tools?
  Stage 2: Design        → Pattern, LLM, nodes, skills, policies, governance
  Stage 3: Code          → YAML topology + per-node system prompts
  Stage 4: Review        → Checklist validation against 8 criteria
  Stage 5: Testing       → Scenario matrix and expected behaviours
  Stage 6: Evaluation    → Correctness, safety, performance metrics
  Stage 7: Output        → Write artifact to /app/artifacts/Users/{username}/Agents/{slug}.md

## Node Prompts

Node system prompts are managed as independent files in the Prompts library.
Edit them there — no changes to this agent spec required.

| Node      | Prompt file                                             |
|-----------|---------------------------------------------------------|
| architect | Getraind/Prompts/agent-builder-architect.md             |
| thinker   | Getraind/Prompts/agent-builder-thinker.md               |
| evaluator | Getraind/Prompts/agent-builder-evaluator.md             |
| router    | Getraind/Prompts/agent-builder-router.md                |

