---
metadata:
  type: hook
  slug: observability
  name: "Full Observability"
  version: "1.0.0"
  description: >
    Platform-wide observability hook. Captures TTFT, prompt/completion tokens,
    cost estimation, per-node latency, tool call timing, and E2E latency.
    Writes structured trace records to MongoDB Traces collection.
  author: getraind
  tags: [observability, metrics, tracing, ttft, tokens, cost, latency]

spec:
  handler: GTAIFCallbackHandler        # class in factory/hooks.py

  # ── Which lifecycle events to capture ──────────────────────────────────────
  events:
    llm_call:   true    # prompt tokens, completion tokens, cost, latency, TTFT
    node_end:   true    # per-LangGraph-node wall-clock time
    tool_end:   true    # per-tool-call wall-clock time
    error:      true    # any error event (LLM, chain, tool)
    run_summary: true   # one final record per agent run

  # ── Time to First Token ────────────────────────────────────────────────────
  ttft:
    enabled: true
    # TTFT is measured from on_chat_model_start → on_chat_model_stream (first token)
    # or equivalently on_llm_start → on_llm_new_token for LangChain callback mode.
    # The first LLM call's TTFT is reported in the run_summary.
    warn_above_ms: 2000   # log a warning if TTFT exceeds this threshold
    alert_above_ms: 5000  # log an error if TTFT exceeds this threshold (SLA breach)

  # ── Token usage ────────────────────────────────────────────────────────────
  tokens:
    track_prompt:     true
    track_completion: true
    track_total:      true
    # Token counts come from usage_metadata on on_chat_model_end events.
    # For Ollama via NATS, ensure the gateway attaches usage_metadata to AIMessage.
    warn_above_total: 50000    # warn if a single run exceeds this many total tokens

  # ── Cost estimation ────────────────────────────────────────────────────────
  cost:
    enabled: true
    currency: USD
    # Pricing is defined in PLATFORM_PRICING in agents/hooks.py.
    # Override per-model here; keys match model name from response metadata.
    pricing_overrides: {}
    # Example override:
    # pricing_overrides:
    #   "gpt-4o-mini": {input_per_1k: 0.00015, output_per_1k: 0.00060}

  # ── Per-node latency ───────────────────────────────────────────────────────
  node_latency:
    enabled: true
    # Records one "node_end" trace per LangGraph node completion.
    # Nodes skipped: LangGraph (top-level), __start__, __end__
    warn_above_ms: 10000   # warn if any single node takes longer than this

  # ── Tool call timing ───────────────────────────────────────────────────────
  tool_latency:
    enabled: true
    warn_above_ms: 5000

  # ── Emit targets ──────────────────────────────────────────────────────────
  emit:
    - target: mongodb
      collection: Traces
      # Each trace document:
      # {session_id, username, agent_slug, event_type, timestamp, ...metrics}
    - target: structlog
      # Emits the run_summary via structlog at INFO level.
      # Captured by the container log driver (e.g. Loki, CloudWatch, Splunk).
      level: info
      events: [run_summary]

  # ── Applies to ────────────────────────────────────────────────────────────
  applies_to_agents: "*"       # wildcard = all agents; override per-agent in agent spec

usage:
  stage: always                # hook fires on every agent run
  instantiation: per_run       # one GTAIFCallbackHandler instance per WebSocket session
  wiring: |
    # In ws.py _handle_chat():
    handler = factory.make_hook(
        session_id=session_id,
        username=user,
        agent_slug=agent_id,
    )
    config = {
        "configurable": {"thread_id": session_id},
        "callbacks": [handler],          # Mode 1: LangChain callback
    }
    async for event in graph.astream_events(state, config, version="v2"):
        await process_stream_event(event, handler)   # Mode 2: LangGraph event
        # ... stream tokens to WebSocket ...

    summary = await handler.finalize()
    await ws.send_json({"type": "metrics", "data": summary})
---

## Description

The Full Observability hook wires `GTAIFCallbackHandler` into every agent run.
It operates in two complementary modes:

**Mode 1 — LangChain AsyncCallbackHandler** (automatic)
Registered via `config["callbacks"]`. Fires `on_llm_start`, `on_llm_new_token`,
`on_llm_end`, `on_chain_*`, `on_tool_*` as LangChain internally triggers them.

**Mode 2 — LangGraph astream_events processor** (primary)
`process_stream_event(event, handler)` is called for every event from
`graph.astream_events(version="v2")`. This is the reliable path since ws.py
already iterates these events for streaming tokens to the client.

Both modes write to the same handler instance — deduplication is handled by
the fact that LangGraph v2 events (`on_chat_model_*`) and LangChain callbacks
(`on_llm_*`) fire from different internal paths and use different run_ids.

## Trace Schema

### `event_type = "llm_call"`
| Field | Type | Description |
|---|---|---|
| `model` | str | Model name from response metadata |
| `prompt_tokens` | int | Input token count |
| `completion_tokens` | int | Output token count |
| `total_tokens` | int | Sum |
| `cost_usd` | float | Estimated USD cost |
| `ttft_ms` | float\|null | Time to first token (ms); null if not streaming |
| `latency_ms` | float | LLM call wall-clock time (ms) |
| `langgraph_node` | str | Node that triggered this LLM call |

### `event_type = "node_end"`
| Field | Type | Description |
|---|---|---|
| `node` | str | LangGraph node id |
| `latency_ms` | float | Node wall-clock time (ms) |

### `event_type = "tool_end"`
| Field | Type | Description |
|---|---|---|
| `tool` | str | Tool name |
| `latency_ms` | float | Tool call wall-clock time (ms) |

### `event_type = "run_summary"`
| Field | Type | Description |
|---|---|---|
| `ttft_ms` | float\|null | TTFT of first LLM call in this run |
| `e2e_latency_ms` | float | Total run wall-clock time |
| `total_prompt_tokens` | int | Cumulative across all LLM calls |
| `total_completion_tokens` | int | Cumulative across all LLM calls |
| `total_tokens` | int | Sum |
| `total_cost_usd` | float | Estimated total USD cost |
| `llm_calls` | int | Number of LLM invocations |
| `tool_calls` | int | Number of tool invocations |
| `node_count` | int | Number of LangGraph node completions |
| `errors` | int | Error event count |

## TTFT Measurement

```
on_chat_model_start          → t₀ recorded
on_chat_model_stream (1st)   → ttft_ms = (t_now − t₀) × 1000
on_chat_model_end            → latency_ms = (t_now − t₀) × 1000, tokens extracted
```

TTFT is `null` for non-streaming calls (e.g. batch inference via NATS).
