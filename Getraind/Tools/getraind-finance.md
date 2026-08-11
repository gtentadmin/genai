---

metadata:
  type: tool
  slug: getraind-finance
  name: "Getraind Finance Ledger"
  version: "1.0.0"
  description: >
    Manage the Getraind finance ledger: record income and expense entries, list and
    filter transactions, delete entries, and view aggregated financial summaries
    broken down by period (MTD, QTD, HTD, YTD) and monthly trend for the last 13
    months. Admin-only — RBAC-gated at the portal layer.
  author: getraind
  tags: [finance, ledger, accounting, income, expenses, portal]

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
          - finance.list
          - finance.add
          - finance.delete
          - finance.summary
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
    finance.list:
      description: "List finance ledger entries. Optionally filter by type (income / expense) and/or date range (ISO date strings). Returns up to `limit` entries, newest first."
      required_params: []
      params:
        type_filter: {type: string, description: "Filter by entry type: 'income' | 'expense' (blank = all)", required: false}
        from_date: {type: string, description: "Start of date range in YYYY-MM-DD format (inclusive, blank = no lower bound)", required: false}
        to_date: {type: string, description: "End of date range in YYYY-MM-DD format (inclusive, blank = no upper bound)", required: false}
        limit: {type: integer, description: "Maximum entries to return (default 100)", required: false}
        skip: {type: integer, description: "Number of entries to skip for pagination (default 0)", required: false}

    finance.add:
      description: "Record a new finance ledger entry (income or expense). Amount must be a positive number. entry_date is the actual transaction date (YYYY-MM-DD)."
      required_params: [username, type, category, description, amount, entry_date]
      params:
        username: {type: string, description: "Calling user's username (posted_by)"}
        type: {type: string, description: "Entry type: 'income' | 'expense'"}
        category: {type: string, description: "Income categories: Service Purchase | Subscription | Consulting | License | Other Income. Expense categories: Infrastructure | Licensing | Operations | Payroll | Marketing | Other Expense"}
        description: {type: string, description: "Free-text description of the transaction"}
        amount: {type: string, description: "Transaction amount as a positive number (e.g. '1500.00')"}
        entry_date: {type: string, description: "Date the transaction occurred (YYYY-MM-DD)"}
        currency: {type: string, description: "Currency code (default: USD)", required: false}
        reference: {type: string, description: "Optional reference identifier (invoice number, PO, etc.)", required: false}

    finance.delete:
      description: "Delete a finance ledger entry by its entry_id."
      required_params: [entry_id]
      params:
        entry_id: {type: string, description: "UUID entry_id of the ledger entry to delete"}

    finance.summary:
      description: "Retrieve an aggregated financial summary: overall balance, income/expense/net broken down by MTD, QTD, HTD, and YTD, plus a monthly trend chart for the last 13 months."
      required_params: []

usage:
  node_type: tool_call
  when_to_use:
    - User asks to view income, expenses, or financial transactions
    - User asks to add a revenue or expense entry
    - User asks for a financial summary, balance, or P&L overview
    - User asks about monthly trends or period-to-date figures
    - User asks to delete a finance entry
  not_for:
    - External accounting system integration
    - Payroll processing or HR operations
    - VM or infrastructure cost management (use getraind-vm or getraind-datacenter)

---

## Getraind Finance Ledger

Wraps all `finance` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `finance.list` | List finance ledger entries |
| `finance.add` | Record a new finance ledger entry (income or expense) |
| `finance.delete` | Delete a finance ledger entry by its entry_id |
| `finance.summary` | Retrieve an aggregated financial summary: overall balance, income/expense/net broken down by MTD, QTD, HTD, and YTD, plus a monthly trend chart for the last 13 months |
