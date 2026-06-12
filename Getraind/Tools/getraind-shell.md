---

metadata:
  type: tool
  slug: getraind-shell
  name: "Shell Command & Script Execution"
  version: "1.0.0"
  description: >
    Run shell commands and scripts locally or on remote hosts via SSH. Supports
    environment variable injection, custom working directory, timeout, and full
    stdout/stderr capture. Remote execution uses paramiko with password, key-file,
    or key-string auth.
  author: getraind
  tags: [shell, bash, ssh, remote, script, command, automation]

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
          - shell.run
          - shell.script
          - shell.remote
          - shell.remote_script
          - shell.sap_host
          - shell.vm_host
          - shell.sap_host_script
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
    shell.run:
      description: "Run a single shell command on the local portal host. Returns stdout, stderr, and exit code."
      required_params: [command]
      params:
        command: {type: string, description: "Shell command to execute (passed to /bin/sh -c)"}
        timeout: {type: integer, description: "Execution timeout in seconds", required: false, default: 60}
        cwd: {type: string, description: "Working directory for the command", required: false}
        env: {type: object, description: "Extra environment variables to inject", required: false}

    shell.script:
      description: "Run a multi-line shell script on the local portal host. The script is written to a temporary file and executed with /bin/bash. Returns stdout, stderr, and exit code."
      required_params: [script]
      params:
        script: {type: string, description: "Multi-line shell script content (bash)"}
        timeout: {type: integer, description: "Execution timeout in seconds", required: false, default: 60}
        cwd: {type: string, description: "Working directory for the command", required: false}
        env: {type: object, description: "Extra environment variables to inject", required: false}

    shell.remote:
      description: "Run a single shell command on a remote host via SSH. Supports password auth, key-file auth, or PEM key string. Returns stdout, stderr, and exit code."
      required_params: [host, command]
      params:
        host: {type: string, description: "Remote host IP or FQDN"}
        command: {type: string, description: "Shell command to run on the remote host"}
        port: {type: integer, description: "SSH port", required: false, default: 22}
        ssh_username: {type: string, description: "SSH username", required: false, default: "root"}
        ssh_password: {type: string, description: "SSH password (leave empty to use key auth)", required: false}
        ssh_key_path: {type: string, description: "Path to SSH private key file on the portal host", required: false}
        ssh_key_text: {type: string, description: "SSH private key content as a PEM string", required: false}
        timeout: {type: integer, description: "Execution timeout in seconds", required: false, default: 60}
        env: {type: object, description: "Extra environment variables to inject", required: false}

    shell.remote_script:
      description: "Upload and run a multi-line shell script on a remote host via SSH. The script is streamed to a temp file on the remote host using SFTP, executed with bash, then deleted. Returns stdout, stderr, and exit code."
      required_params: [host, script]
      params:
        host: {type: string, description: "Remote host IP or FQDN"}
        script: {type: string, description: "Multi-line bash script content to run on the remote host"}
        port: {type: integer, description: "SSH port", required: false, default: 22}
        ssh_username: {type: string, description: "SSH username", required: false, default: "root"}
        ssh_password: {type: string, description: "SSH password (leave empty to use key auth)", required: false}
        ssh_key_path: {type: string, description: "Path to SSH private key file on the portal host", required: false}
        ssh_key_text: {type: string, description: "SSH private key content as a PEM string", required: false}
        timeout: {type: integer, description: "Execution timeout in seconds", required: false, default: 60}
        env: {type: object, description: "Extra environment variables to inject", required: false}

    shell.sap_host:
      description: "Run a shell command on a SAP application server. SSH credentials are resolved automatically from the SAP resource record — they are never provided as task parameters."
      required_params: [resource_name, sid, tenant, command]
      params:
        resource_name: {type: string, description: "SAP ResourceName (used to look up the host and SSH credentials)"}
        sid: {type: string, description: "Three-character SAP System ID"}
        tenant: {type: string, description: "Caller's active tenant"}
        command: {type: string, description: "Shell command to run on the SAP host"}
        timeout: {type: integer, description: "Execution timeout in seconds", required: false, default: 60}

    shell.vm_host:
      description: "Run a shell command on a managed VM. The VM's IP is looked up from the VMs collection; SSH credentials are resolved from the VM's DataCenter record. Neither the IP nor credentials are passed as task parameters."
      required_params: [vm_name, command]
      params:
        vm_name: {type: string, description: "VM name (as registered in the portal)"}
        command: {type: string, description: "Shell command to run on the VM"}
        timeout: {type: integer, description: "Execution timeout in seconds", required: false, default: 60}

    shell.sap_host_script:
      description: "Upload and execute a multi-line shell script on a SAP application server. Credentials are auto-resolved — never passed as parameters."
      required_params: [resource_name, sid, tenant, script]
      params:
        resource_name: {type: string, description: "SAP ResourceName"}
        sid: {type: string, description: "Three-character SAP System ID"}
        tenant: {type: string, description: "Caller's active tenant"}
        script: {type: string, description: "Multi-line bash script body (without shebang)"}
        timeout: {type: integer, description: "Execution timeout in seconds", required: false, default: 60}
        env: {type: object, description: "Extra environment variables to inject", required: false}

usage:
  node_type: tool_call
  when_to_use:
    - User wants to run a shell command on the local portal host
    - User wants to run a script (multi-line) locally
    - User wants to execute a command on a remote server via SSH
    - User wants to run a shell script on a remote host via SSH
    - Workflow step needs to run OS-level operations
  not_for:
    - Python code execution (use getraind-python tasks)
    - Ansible playbook execution (use the Ansible task group)

---

## Shell Command & Script Execution

Wraps all `shell` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `shell.run` | Run a single shell command on the local portal host |
| `shell.script` | Run a multi-line shell script on the local portal host |
| `shell.remote` | Run a single shell command on a remote host via SSH |
| `shell.remote_script` | Upload and run a multi-line shell script on a remote host via SSH |
| `shell.sap_host` | Run a shell command on a SAP application server |
| `shell.vm_host` | Run a shell command on a managed VM |
| `shell.sap_host_script` | Upload and execute a multi-line shell script on a SAP application server |
