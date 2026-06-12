---

metadata:
  type: tool
  slug: getraind-python
  name: "Python Code & Script Execution"
  version: "1.0.0"
  description: >
    Execute Python code inline, run Python script files, call named functions from
    importable modules, or run Python on a remote host via SSH. Inline execution
    uses an isolated namespace; script execution uses a subprocess for full
    isolation. All modes return stdout, stderr, and an output value.
  author: getraind
  tags: [python, script, code, function, remote, automation]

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
          - python.run
          - python.script
          - python.function
          - python.remote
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
    python.run:
      description: "Execute inline Python code in an isolated namespace. Inject input values via the `variables` dict — they are available directly in the code by name. Set `output = <value>` in your code to return data. stdout/stderr are captured via sys.stdout/stderr redirection."
      required_params: [code]
      params:
        code: {type: string, description: "Python code to execute"}
        variables: {type: object, description: "Variables to inject into the execution namespace", required: false}
        timeout: {type: integer, description: "Maximum execution time in seconds", required: false, default: 30}

    python.script:
      description: "Run a Python script file via subprocess (full process isolation). Pass arguments as a list. Optionally set environment variables. Returns stdout, stderr, and exit code."
      required_params: [script_path]
      params:
        script_path: {type: string, description: "Absolute path to the .py script file on the portal host"}
        args: {type: array, description: "List of string arguments to pass to the script", required: false}
        cwd: {type: string, description: "Working directory (defaults to script directory)", required: false}
        env: {type: object, description: "Extra environment variables to inject", required: false}
        timeout: {type: integer, description: "Execution timeout in seconds", required: false, default: 60}
        python_bin: {type: string, description: "Python interpreter path (default: current interpreter)", required: false}

    python.function:
      description: "Import a Python module by dotted path and call a named function with keyword arguments. The function must be importable from the portal's Python environment. Returns whatever the function returns."
      required_params: [module_path, function_name]
      params:
        module_path: {type: string, description: "Dotted module path (e.g. app.tools.sap.SAPRepo)"}
        function_name: {type: string, description: "Name of the function or method to call"}
        kwargs: {type: object, description: "Keyword arguments to pass to the function", required: false}
        timeout: {type: integer, description: "Execution timeout in seconds", required: false, default: 30}

    python.remote:
      description: "Run a Python command or multi-line Python script on a remote host via SSH. The code is passed as stdin to the remote Python interpreter. Supports the same SSH auth options as getraind-shell remote tasks."
      required_params: [host, code]
      params:
        host: {type: string, description: "Remote host IP or FQDN"}
        code: {type: string, description: "Python code to execute on the remote host"}
        port: {type: integer, description: "SSH port", required: false, default: 22}
        ssh_username: {type: string, description: "SSH username", required: false, default: "root"}
        ssh_password: {type: string, description: "SSH password (leave empty to use key auth)", required: false}
        ssh_key_path: {type: string, description: "Path to SSH private key file on the portal host", required: false}
        ssh_key_text: {type: string, description: "SSH private key content as a PEM string", required: false}
        python_bin: {type: string, description: "Python binary on remote host (default: python3)", required: false, default: "python3"}
        timeout: {type: integer, description: "Execution timeout in seconds", required: false, default: 60}
        env: {type: object, description: "Extra environment variables to inject on the remote host", required: false}

usage:
  node_type: tool_call
  when_to_use:
    - User wants to run inline Python code as part of a workflow
    - User wants to execute a Python script file
    - User wants to call a specific Python function from a module
    - User wants to run Python on a remote host via SSH
    - Workflow step needs custom Python logic
  not_for:
    - Shell or bash scripts (use getraind-shell tasks)
    - Running arbitrary untrusted user code in production (no sandbox isolation)

---

## Python Code & Script Execution

Wraps all `python` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `python.run` | Execute inline Python code in an isolated namespace |
| `python.script` | Run a Python script file via subprocess (full process isolation) |
| `python.function` | Import a Python module by dotted path and call a named function with keyword arguments |
| `python.remote` | Run a Python command or multi-line Python script on a remote host via SSH |
