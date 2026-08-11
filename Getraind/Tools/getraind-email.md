---

metadata:
  type: tool
  slug: getraind-email
  name: "Getraind Email Management"
  version: "1.0.0"
  description: >
    Manage email templates and send bulk email campaigns. Templates store HTML with
    merge-tag placeholders ({{name}}, {{action_url}}, etc.). Campaigns target 'all'
    users, a specific tenant, or a specific group, and are dispatched asynchronously
    via APScheduler. Admins only — RBAC-gated at the portal layer.
  author: getraind
  tags: [email, campaigns, templates, notifications, portal]

spec:
  callable:
    type: portal_task
    endpoint: "/api/jobs/tasks/{operation}/run"
    method: POST
    auth: session_cookie
  schema:
    inputs:
      operation:
        type: string
        required: true
        description: "Task name to execute"
        enum:
          - email.send
          - email.list_templates
          - email.get_template
          - email.create_template
          - email.update_template
          - email.delete_template
          - email.list_campaigns
          - email.get_campaign
          - email.send_campaign
      params:
        type: object
        required: true
        description: "Operation-specific parameters (see operations below)"
    outputs:
      success:
        type: boolean
      data:
        type: object
      error:
        type: string

  operations:
    email.send:
      description: "Send an email immediately to one or more recipients with a given subject and HTML body. SMTP credentials are read from environment variables (SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM). Returns {message, sent, failed} synchronously."
      required_params: [to, subject, html]
      params:
        to: {type: string, description: "Recipient email address, or comma-separated list of addresses"}
        subject: {type: string, description: "Email subject line"}
        html: {type: string, description: "Full HTML body to send"}
        sender: {type: string, description: "Override the From address (uses SMTP_FROM env var if omitted)", required: false}

    email.list_templates:
      description: "List all email templates (name, subject, description — no HTML body)."
      required_params: []

    email.get_template:
      description: "Fetch a single email template by name, including its full HTML body."
      required_params: [name]
      params:
        name: {type: string, description: "Template name to retrieve"}

    email.create_template:
      description: "Create a new email template. If no HTML is provided, a styled default placeholder template is generated automatically."
      required_params: [name]
      params:
        name: {type: string, description: "Unique template name (used as the lookup key)"}
        subject: {type: string, description: "Default email subject line", required: false}
        description: {type: string, description: "Short description of the template's purpose", required: false}
        html: {type: string, description: "Full HTML body (leave blank to use auto-generated default)", required: false}

    email.update_template:
      description: "Update the subject, description, or HTML body of an existing email template."
      required_params: [name]
      params:
        name: {type: string, description: "Template name to update"}
        subject: {type: string, description: "New subject line", required: false}
        description: {type: string, description: "New description", required: false}
        html: {type: string, description: "New HTML body", required: false}

    email.delete_template:
      description: "Delete an email template by name."
      required_params: [name]
      params:
        name: {type: string, description: "Template name to delete"}

    email.list_campaigns:
      description: "List recent email campaigns with their status (queued / sending / done / failed), audience, sent count, and failure count."
      required_params: []
      params:
        limit: {type: integer, description: "Maximum number of campaigns to return (default 50)", required: false}

    email.get_campaign:
      description: "Fetch the status and details of a specific email campaign by its campaign_id."
      required_params: [campaign_id]
      params:
        campaign_id: {type: string, description: "UUID campaign_id to look up"}

    email.send_campaign:
      description: "Queue and send a bulk email campaign. Audience options: 'all' (every user), 'tenant:<name>' (one tenant), or 'group:<name>' (one UDG group). The campaign is dispatched asynchronously — returns a campaign_id immediately."
      required_params: [username, subject, html, audience]
      params:
        username: {type: string, description: "Calling user's username (recorded as sent_by)"}
        subject: {type: string, description: "Email subject line"}
        html: {type: string, description: "Full HTML body for the campaign email"}
        audience: {type: string, description: "Target audience: 'all' | 'tenant:<tenant_name>' | 'group:<group_name>'"}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list or view email templates
    - User asks to create or update an email template
    - User asks to send a bulk email campaign
    - User asks to view the status of a sent campaign
    - User asks about email campaign delivery or history
  not_for:
    - Transactional system emails (password reset, verification) — those fire automatically
    - Blog post management (use getraind-blogs)
    - Service desk notifications (use getraind-servicedesk)

---

## Getraind Email Management

Wraps all `email` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `email.send` | Send an email immediately to one or more recipients with a given subject and HTML body |
| `email.list_templates` | List all email templates (name, subject, description — no HTML body) |
| `email.get_template` | Fetch a single email template by name, including its full HTML body |
| `email.create_template` | Create a new email template |
| `email.update_template` | Update the subject, description, or HTML body of an existing email template |
| `email.delete_template` | Delete an email template by name |
| `email.list_campaigns` | List recent email campaigns with their status (queued / sending / done / failed), audience, sent count, and failure count |
| `email.get_campaign` | Fetch the status and details of a specific email campaign by its campaign_id |
| `email.send_campaign` | Queue and send a bulk email campaign |
