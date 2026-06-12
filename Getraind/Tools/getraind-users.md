---

metadata:
  type: tool
  slug: getraind-users
  name: "Getraind User Management"
  version: "1.0.0"
  description: >
    Manage platform users: list, view, invite, update, verify, and resend
    invitations. Visibility is scoped by the caller's BIG group role. RBAC-gated at
    the portal layer.
  author: getraind
  tags: [users, iam, authentication, keycloak, portal]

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
          - user.list
          - user.get
          - user.invite
          - user.update
          - user.verify
          - user.resend-invite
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
    user.list:
      description: "List all users visible to the caller based on their BIG group role."
      required_params: [username, group]
      params:
        username: {type: string, description: "Calling user's username"}
        group: {type: string, description: "Caller's primary BIG group (e.g. WebDmnAdmin, WebEntAdmin)"}

    user.get:
      description: "Fetch a single user's profile by username."
      required_params: [username, target_user]
      params:
        username: {type: string, description: "Calling user's username (for auth context)"}
        target_user: {type: string, description: "Username of the user to fetch"}

    user.invite:
      description: "Invite a user by email to a tenant and group. If the user already exists they are enrolled immediately; otherwise an invite email is sent."
      required_params: [email, tenant, groupname, requested_by]
      params:
        email: {type: string, description: "Email address of the invitee"}
        tenant: {type: string, description: "Target tenant name"}
        groupname: {type: string, description: "Target UDG group name (e.g. DevOps, EntAdmin)"}
        requested_by: {type: string, description: "Username of the person sending the invite"}

    user.update:
      description: "Update a user's profile fields (firstname, lastname, email, default tenant)."
      required_params: [username, user_id, email]
      params:
        username: {type: string, description: "Calling user's username"}
        user_id: {type: string, description: "Keycloak user ID of the target user"}
        firstname: {type: string, description: "New first name", required: false}
        lastname: {type: string, description: "New last name", required: false}
        email: {type: string, description: "New email address"}
        deftenant: {type: string, description: "New default tenant", required: false, default: "Getraind"}

    user.verify:
      description: "Send a Keycloak email-verification link to a user."
      required_params: [username, user_id]
      params:
        username: {type: string, description: "Calling user's username"}
        user_id: {type: string, description: "Keycloak user ID of the target user"}

    user.resend-invite:
      description: "Resend a pending invitation email to a user who hasn't yet registered."
      required_params: [username, user_id]
      params:
        username: {type: string, description: "Calling user's username"}
        user_id: {type: string, description: "Keycloak user ID of the target user"}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list, search, or view users
    - User asks to invite a new user to a tenant or group
    - User asks to update a user's profile or email
    - User asks to send a verification or re-invite email
  not_for:
    - Managing groups or roles (use getraind-groups or getraind-roles)
    - Keycloak realm-level administration

---

## Getraind User Management

Wraps all `user` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `user.list` | List all users visible to the caller based on their BIG group role |
| `user.get` | Fetch a single user's profile by username |
| `user.invite` | Invite a user by email to a tenant and group |
| `user.update` | Update a user's profile fields (firstname, lastname, email, default tenant) |
| `user.verify` | Send a Keycloak email-verification link to a user |
| `user.resend-invite` | Resend a pending invitation email to a user who hasn't yet registered |
