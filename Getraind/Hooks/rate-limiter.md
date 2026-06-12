---
metadata:
  type: hook
  slug: rate-limiter
  name: "Rate Limiter"
  version: "1.0.0"
  description: >
    Enforces per-user and per-session request rate limits to prevent abuse,
    runaway automation, and accidental DDoS of the LLM gateway. Uses a sliding
    window counter stored in Redis (if available) or in-memory as fallback.
  author: getraind
  tags: [rate-limit, throttle, abuse-prevention, session, redis, gateway]

spec:
  handler: RateLimiterHook          # class in factory/hooks.py

  limits:
    # ── Per-session limits ─────────────────────────────────────────────────
    per_session:
      max_requests_per_minute: 10   # max agent invocations per session per minute
      max_requests_per_hour:   60   # max agent invocations per session per hour
      burst_allowance:         3    # allow a short burst of up to 3 extra requests

    # ── Per-user limits ────────────────────────────────────────────────────
    per_user:
      max_requests_per_minute: 20   # aggregated across all sessions
      max_requests_per_hour:   200
      max_requests_per_day:    1000

    # ── Per-tenant limits (shared quota) ──────────────────────────────────
    per_tenant:
      max_requests_per_minute: 100
      max_requests_per_hour:   2000

  # ── Sliding window counter backend ────────────────────────────────────────
  backend:
    primary: redis                  # uses REDIS_URL from environment
    fallback: in_memory             # in-process dict; resets on restart
    key_prefix: "gtaif:ratelimit"

  # ── Actions on limit hit ──────────────────────────────────────────────────
  on_limit_hit:
    action: reject                  # reject | delay | queue
    http_status: 429
    retry_after_seconds: 60
    message: >
      Rate limit reached. Please wait a moment before sending another message.
      If you need higher throughput for automation, contact your platform admin.

  # ── Exemptions ────────────────────────────────────────────────────────────
  exemptions:
    - role: WebDmnAdmin             # super-admins are exempt from per-user limits
      bypass_limits: [per_user, per_session]
    - agent_slug: health-check      # internal health-check agent is exempt
      bypass_limits: ["*"]

  # ── Monitoring ────────────────────────────────────────────────────────────
  monitoring:
    log_on_limit: true
    log_level: warning
    track_in_traces: true           # record throttle events in MongoDB Traces
    alert_admin_above_threshold: 50 # alert WebDmnAdmin if any user hits limit > 50×/day

  applies_to_agents: "*"

usage:
  priority: 0                       # runs before any other hook — gateway enforcement
  when_to_use:
    - Applied at the WebSocket and REST chat endpoints before agent invocation
  not_for:
    - Internal NATS-triggered agent runs (not user-initiated)
---

## Rate Limiter Hook

Prevents individual users or sessions from monopolising the LLM gateway,
and protects against misconfigured automation scripts that hammer the API.

### Limit Hierarchy

```
per_session  ──── 10 req/min, 60 req/hr  (single browser tab or API session)
per_user     ──── 20 req/min, 200 req/hr (all sessions combined)
per_tenant   ──── 100 req/min, 2000 req/hr (all users in the tenant)
```

### Backend

Uses Redis for distributed rate limiting when multiple GTAIF replicas are
running. Falls back to an in-process dict if Redis is unavailable — limits
apply per-process in that case (appropriate for single-replica deployments).

### Burst Allowance

A burst allowance of 3 extra requests per minute is granted to handle
legitimate rapid follow-up messages (e.g. "actually, also check X"). After
the burst is consumed, the window enforces strictly.

### Adjusting Limits

Edit the `limits` section and the PrimitivesRegistry watchdog will hot-reload
the updated values within ~5 seconds. No container restart required.
