---

metadata:
  type: tool
  slug: getraind-db
  name: "Getraind HANA DB Management"
  version: "1.0.0"
  description: >
    Manage SAP HANA databases: check system connectivity, view process status,
    discover tenant databases, and perform full user lifecycle operations (list,
    create, delete, lock, unlock, change password, change validity, assign role).
    Credentials are resolved from MongoDB — no plaintext passwords in task params.
    RBAC-gated at the portal layer.
  author: getraind
  tags: [hana, db, sap, database, user-management, portal]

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
          - db.list
          - db.get
          - db.check_connectivity
          - db.get_status
          - db.list_tenants
          - db.get_license
          - db.list_users
          - db.get_user
          - db.create_user
          - db.delete_user
          - db.lock_user
          - db.unlock_user
          - db.change_user_password
          - db.change_user_validity
          - db.assign_role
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
    db.list:
      description: "List all HANA DB resources registered in the portal (short compound IDs)."
      required_params: [tenant]
      params:
        tenant: {type: string, description: "Caller's active tenant"}
        is_super_admin: {type: boolean, description: "Whether the caller is a platform super-admin", required: false}
        udg_groups: {type: array, description: "Caller's UDG group names for visibility filtering", required: false}

    db.get:
      description: "Fetch a single HANA DB resource document by SID and resource name."
      required_params: [resource_name, sid, tenant]
      params:
        resource_name: {type: string, description: "DB ResourceName (as registered in the portal)"}
        sid: {type: string, description: "Three-character HANA System ID (e.g. HDB)"}
        tenant: {type: string, description: "Caller's active tenant"}

    db.check_connectivity:
      description: "Test HANA system DB connectivity for a registered resource. Returns {connected: bool} plus any error message."
      required_params: [resource_name, sid]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}

    db.get_status:
      description: "Retrieve the HANA process list and overall status (Running / Not Running) for a registered HANA system via its WSDL endpoint."
      required_params: [resource_name, sid]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}

    db.list_tenants:
      description: "Discover and list tenant databases available on a HANA system DB."
      required_params: [resource_name, sid]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}

    db.get_license:
      description: "Retrieve HANA license information (hardware key, product, expiry) from M_LICENSE."
      required_params: [resource_name, sid]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}

    db.list_users:
      description: "List all users in a HANA tenant DB — returns USER_NAME, VALID_FROM, VALID_UNTIL, and USER_DEACTIVATED for each user."
      required_params: [resource_name, sid, tenant_db]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}
        tenant_db: {type: string, description: "Tenant database name (e.g. SYSTEMDB, TENANT1)"}

    db.get_user:
      description: "Fetch details for a single HANA DB user (validity, active status)."
      required_params: [resource_name, sid, tenant_db, hana_username]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}
        tenant_db: {type: string, description: "Tenant database name"}
        hana_username: {type: string, description: "HANA DB username to look up"}

    db.create_user:
      description: "Create a new HANA DB user with an initial password and validity date. Also grants USER_CREATE_ROLE to the new user."
      required_params: [resource_name, sid, tenant_db, hana_username, password, valid_until]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}
        tenant_db: {type: string, description: "Tenant database name"}
        hana_username: {type: string, description: "New HANA DB username (will be uppercased by HANA)"}
        password: {type: string, description: "Initial password for the new user"}
        valid_until: {type: string, description: "Validity expiry date in YYYY-MM-DD format (e.g. 2027-12-31)"}

    db.delete_user:
      description: "Drop a HANA DB user (CASCADE — removes all owned objects)."
      required_params: [resource_name, sid, tenant_db, hana_username]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}
        tenant_db: {type: string, description: "Tenant database name"}
        hana_username: {type: string, description: "HANA DB username to delete"}

    db.lock_user:
      description: "Deactivate (lock) a HANA DB user so they cannot log in."
      required_params: [resource_name, sid, tenant_db, hana_username]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}
        tenant_db: {type: string, description: "Tenant database name"}
        hana_username: {type: string, description: "HANA DB username to lock"}

    db.unlock_user:
      description: "Activate (unlock) a previously deactivated HANA DB user."
      required_params: [resource_name, sid, tenant_db, hana_username]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}
        tenant_db: {type: string, description: "Tenant database name"}
        hana_username: {type: string, description: "HANA DB username to unlock"}

    db.change_user_password:
      description: "Change the password for an existing HANA DB user."
      required_params: [resource_name, sid, tenant_db, hana_username, new_password]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}
        tenant_db: {type: string, description: "Tenant database name"}
        hana_username: {type: string, description: "HANA DB username whose password to change"}
        new_password: {type: string, description: "New password for the user"}

    db.change_user_validity:
      description: "Extend or change the validity expiry date for a HANA DB user."
      required_params: [resource_name, sid, tenant_db, hana_username, valid_until]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}
        tenant_db: {type: string, description: "Tenant database name"}
        hana_username: {type: string, description: "HANA DB username"}
        valid_until: {type: string, description: "New validity expiry date in YYYY-MM-DD format"}

    db.assign_role:
      description: "Grant a HANA DB role to an existing user."
      required_params: [resource_name, sid, tenant_db, hana_username, role_name]
      params:
        resource_name: {type: string, description: "DB ResourceName"}
        sid: {type: string, description: "Three-character HANA SID"}
        tenant_db: {type: string, description: "Tenant database name"}
        hana_username: {type: string, description: "HANA DB username to grant the role to"}
        role_name: {type: string, description: "HANA DB role name to grant (e.g. USER_CREATE_ROLE)"}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to check HANA DB connectivity or system status
    - User asks to list or view HANA DB resources
    - User asks to list tenant databases for a HANA system
    - User asks to list, create, or manage HANA DB users
    - User asks to lock, unlock, delete, or update a HANA DB user
    - User asks to view HANA license information
  not_for:
    - SAP ABAP system management (use getraind-sap)
    - VM or datacenter management (use getraind-vm or getraind-datacenter)
    - Getraind portal user management (use getraind-users)

---

## Getraind HANA DB Management

Wraps all `db` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `db.list` | List all HANA DB resources registered in the portal (short compound IDs) |
| `db.get` | Fetch a single HANA DB resource document by SID and resource name |
| `db.check_connectivity` | Test HANA system DB connectivity for a registered resource |
| `db.get_status` | Retrieve the HANA process list and overall status (Running / Not Running) for a registered HANA system via its WSDL endpoint |
| `db.list_tenants` | Discover and list tenant databases available on a HANA system DB |
| `db.get_license` | Retrieve HANA license information (hardware key, product, expiry) from M_LICENSE |
| `db.list_users` | List all users in a HANA tenant DB — returns USER_NAME, VALID_FROM, VALID_UNTIL, and USER_DEACTIVATED for each user |
| `db.get_user` | Fetch details for a single HANA DB user (validity, active status) |
| `db.create_user` | Create a new HANA DB user with an initial password and validity date |
| `db.delete_user` | Drop a HANA DB user (CASCADE — removes all owned objects) |
| `db.lock_user` | Deactivate (lock) a HANA DB user so they cannot log in |
| `db.unlock_user` | Activate (unlock) a previously deactivated HANA DB user |
| `db.change_user_password` | Change the password for an existing HANA DB user |
| `db.change_user_validity` | Extend or change the validity expiry date for a HANA DB user |
| `db.assign_role` | Grant a HANA DB role to an existing user |
