# ITFlow MCP Server

An [MCP](https://modelcontextprotocol.io) (Model Context Protocol) server that lets AI
agents communicate with an [ITFlow](https://www.itflow.org/) instance, an IT documentation,
ticketing and accounting system for small MSPs, through its v1 REST API.

Every documented ITFlow API module becomes a set of tools an agent can call:
list clients, create tickets, manage assets and contacts, look up credentials,
read invoices, and more.

Built on the [MCP Python SDK](https://py.sdk.modelcontextprotocol.io) (v2, `MCPServer`).

The tool surface follows the ITFlow 26.12.4 API reference. Every endpoint in it
was also called against a running 26.12 instance, and 99 of the 105 read filters
were confirmed to work. The first version was written against 26.08.2;
authentication was re-checked against a current install, which is why the key now
travels in a header.

## Disclaimer

This is an **unofficial, fan-made contribution**. It is **not** associated with, endorsed
by, or affiliated with the [ITFlow](https://www.itflow.org/) organization in any way.

The author is not a programmer by trade. They built this because they run their own
ITFlow instance and wanted to connect it to AI to improve their day-to-day workflows.

This project was written **with the assistance of a large language model (LLM)**. Please
review the code before relying on it, especially for anything security-sensitive.

## ITFlow API coverage

Tools are generated from the module reference in
[https://docs.itflow.org/api](https://docs.itflow.org/api), with one tool per

`{module}/{endpoint}` (197 tools across 38 modules). The columns are the three
permission levels, so each row shows what you get at each level:

| Module | `read` | `write` | `delete` |
|---|---|---|---|
| `clients` | `clients_read` | `clients_create`, `clients_update`, `clients_archive`, `clients_unarchive` | `clients_delete` |
| `contacts` | `contacts_read` | `contacts_create`, `contacts_update`, `contacts_archive`, `contacts_unarchive` | `contacts_delete` |
| `contact_notes` | `contact_notes_read` | `contact_notes_create`, `contact_notes_archive`, `contact_notes_unarchive` | `contact_notes_delete` |
| `portal_invites` | `portal_invites_read` | `portal_invites_create`, `portal_invites_cancel` | — |
| `tickets` | `tickets_read` | `tickets_create`, `tickets_update`, `tickets_resolve`, `tickets_close`, `tickets_reopen` | `tickets_delete` |
| `ticket_replies` | `ticket_replies_read` | `ticket_replies_create`, `ticket_replies_update`, `ticket_replies_archive` | — |
| `ticket_ccs` | `ticket_ccs_read` | `ticket_ccs_create` | `ticket_ccs_delete` |
| `tasks` | `tasks_read` | `tasks_create`, `tasks_update`, `tasks_complete` | `tasks_delete` |
| `task_approvals` | — | `task_approvals_create`, `task_approvals_approve` | `task_approvals_delete` |
| `recurring_tickets` | `recurring_tickets_read` | `recurring_tickets_create`, `recurring_tickets_update`, `recurring_tickets_raise`, `recurring_tickets_status` | `recurring_tickets_delete` |
| `technicians` | `technicians_read`, `technicians_time` | — | — |
| `kb_articles` | `kb_articles_read` | `kb_articles_create`, `kb_articles_update`, `kb_articles_archive`, `kb_articles_unarchive` | `kb_articles_delete` |
| `projects` | `projects_read` | `projects_create`, `projects_update`, `projects_apply_template`, `projects_complete`, `projects_reopen`, `projects_archive`, `projects_unarchive` | `projects_delete` |
| `assets` | `assets_read` | `assets_create`, `assets_update`, `assets_archive`, `assets_unarchive` | `assets_delete` |
| `asset_interfaces` | `asset_interfaces_read` | `asset_interfaces_create`, `asset_interfaces_update` | `asset_interfaces_delete` |
| `asset_notes` | `asset_notes_read` | `asset_notes_create`, `asset_notes_archive`, `asset_notes_unarchive` | `asset_notes_delete` |
| `networks` | `networks_read` | `networks_create`, `networks_update`, `networks_archive`, `networks_unarchive` | `networks_delete` |
| `network_ips` | `network_ips_read` | `network_ips_create`, `network_ips_update` | `network_ips_delete` |
| `credentials` | `credentials_read` | `credentials_create`, `credentials_update`, `credentials_archive`, `credentials_unarchive` | `credentials_delete` |
| `software` (licenses) | `software_read` | `software_create`, `software_update`, `software_archive`, `software_unarchive`, `software_seats`, `software_renew` | `software_delete` |
| `software_keys` | `software_keys_read` | `software_keys_update` | `software_keys_delete` |
| `domains` | `domains_read` | `domains_create`, `domains_update`, `domains_archive`, `domains_unarchive` | `domains_delete` |
| `certificates` | `certificates_read` | `certificates_create`, `certificates_update`, `certificates_archive`, `certificates_unarchive` | `certificates_delete` |
| `services` | `services_read` | `services_create`, `services_update`, `services_archive`, `services_unarchive` | `services_delete` |
| `documents` | `documents_read` | `documents_create`, `documents_update`, `documents_archive`, `documents_unarchive` | `documents_delete` |
| `files` | `files_read` | `files_create`, `files_update`, `files_archive`, `files_unarchive` | `files_delete` |
| `folders` | `folders_read` | `folders_create`, `folders_update` | `folders_delete` |
| `invoices` | `invoices_read` | `invoices_create`, `invoices_update`, `invoices_send`, `invoices_mark_sent`, `invoices_cancel` | `invoices_delete` |
| `invoice_items` | `invoice_items_read` | `invoice_items_create`, `invoice_items_update` | `invoice_items_delete` |
| `quotes` | `quotes_read` | `quotes_create`, `quotes_update`, `quotes_send`, `quotes_mark_sent`, `quotes_accept`, `quotes_decline`, `quotes_invoice` | `quotes_delete` |
| `quote_items` | `quote_items_read` | `quote_items_create`, `quote_items_update` | `quote_items_delete` |
| `products` | `products_read` | `products_create`, `products_update`, `products_archive`, `products_unarchive` | `products_delete` |
| `payments` | `payments_read` | `payments_create`, `payments_update`, `payments_send` | `payments_delete` |
| `recurring_invoices` | `recurring_invoices_read` | `recurring_invoices_update`, `recurring_invoices_status` | `recurring_invoices_delete` |
| `locations` | `locations_read` | `locations_create`, `locations_update`, `locations_archive`, `locations_unarchive` | `locations_delete` |
| `vendors` | `vendors_read` | `vendors_create`, `vendors_update`, `vendors_archive`, `vendors_unarchive` | `vendors_delete` |
| `expenses` | `expenses_read` | `expenses_create`, `expenses_update` | `expenses_delete` |
| `taxes` | `taxes_read` | — | — |

Not covered, on purpose:

- **Modules not mapped:** contracts, calendar and trips, tags, categories, and
  roles. Their field lists were not checked against the docs, and a guessed
  field list is worse than an absent module.
- **List and object fields.** ITFlow takes some values as lists or objects: an
  invoice's `items`, an asset's `asset_specs`, a license's `software_keys`, a
  recurring ticket's `tasks`, a quote's `recurring`, and tag or category lists.
  This server passes scalar values only, so those fields are left out or
  described in the tool's notes. For an invoice or a quote, create it with no
  lines and add them through `invoice_items` or `quote_items`.
- **`files/download.php`**, which answers with the file itself rather than the
  JSON envelope.

Plus two helper tools (always available, regardless of permissions):

- `itflow_status`: show the server's configuration and (with `ping: true`) run a
  live test call against ITFlow.
- `itflow_list_modules`: discover all modules and their tools (only lists the
  tools currently enabled).

Which of these tools the AI actually gets is controlled by
`MCP_TOOL_PERMISSIONS` — see [Tool permissions](#tool-permissions).

Notes from the ITFlow docs that the server enforces or documents:

- Reads return 50 records by default; pass `limit`/`offset` to paginate.
- Some reads answer only about one parent, and say so when you call them bare:
  `contact_notes` wants `contact_id` or `contact_note_id`, `tasks` and
  `ticket_ccs` want `ticket_id` or their own id, `asset_interfaces`,
  `asset_notes`, `network_ips` and `software_keys` want their parent or their own
  id, `invoice_items` and `quote_items` want `invoice_id`/`quote_id` or
  `item_id`, and `portal_invites` wants `client_id`. Each of those tool
  descriptions names the filter, and the test suite checks that it still does.
- ITFlow ignores a parameter it does not know. A filter that reports no match, or
  that rejects a bad value, is one it acts on. That is how the filters above were
  checked against a live install.
- `client_id` names the client a write applies to. A key acts as its agent, so a
  write has to name a client that agent can see.
- The API key is sent in the `X-API-Key` header on every request, reads included.
  ITFlow answers 401 for a key passed as `?api_key=` because request URLs reach
  web server access logs. Writes also send `api_key` in the JSON body, which
  ITFlow still accepts, so an older install keeps working. The key comes from
  `ITFLOW_API_KEY` and is never a tool parameter.
- `credentials_*` tools automatically send `api_key_decrypt_password` from
  `ITFLOW_API_KEY_PASSWORD` in the request body. ITFlow requires it for every
  credential operation, including reads, so a credential read is a GET with a
  JSON body.
- ITFlow's standard response envelope (`success`, `message`, `count`, `data`) is
  returned verbatim; `success: "False"` is surfaced as a tool error so the agent
  can react to it.

## Tool permissions

The AI only gets tools it is allowed to use. `MCP_TOOL_PERMISSIONS` gates tools
by what the underlying ITFlow call does to a record:

| Level | What it allows | Example tools |
|---|---|---|
| `read` | List or fetch records. Changes nothing. | `clients_read`, `assets_read`, `invoices_read`, `technicians_time` |
| `write` | Create a record, change one, or move it between states. State changes such as archive, resolve, cancel and send can be undone, but the AI **will change your data** when it calls them. | `tickets_create`, `clients_update`, `projects_archive`, `invoices_send`, `quotes_accept` |
| `delete` | **Permanently remove a record.** Deletions cannot be undone. | `assets_delete`, `contacts_delete`, `invoices_delete` |

A state change sits in `write` rather than `delete` because it can be reversed:
an archived client can be unarchived, and a cancelled invoice stays on file.
Only removing a record is a level of its own.

```bash
MCP_TOOL_PERMISSIONS=read              # AI can only look at data (default)
MCP_TOOL_PERMISSIONS=read,write        # AI can look at and change data
MCP_TOOL_PERMISSIONS=read,write,delete # full control — dangerous
```

How it works:

- Levels are combined with commas; a higher level does **not** imply lower
  ones — list everything you want.
- Unset/empty defaults to `read` only, so a fresh install is read-only.
- Disallowed tools are **not registered**: they never appear in the tool list
  the AI sees, so the model cannot call what it cannot see. (The ITFlow API
  key's own scope is an independent second layer of control.)
- Typos (e.g. `MCP_TOOL_PERMISSIONS=read,rite`) make the server refuse to
  start rather than silently fall back.
- `itflow_status` and `itflow_list_modules` always report the active
  permission set, so you (or the agent) can verify what is enabled.

> **Warning:** enabling `delete` lets the AI permanently delete records in
> your ITFlow instance, including related data such as an asset's network
> interfaces or an invoice's payments. Only enable it deliberately, and consider
> scoping `ITFLOW_API_KEY` to a single client as a safety net. `itflow-mcp-server check`
> also prints a warning to the console when delete permission is active.

Many ITFlow delete endpoints refuse until the record is archived, so an agent
with `delete` normally needs `write` as well. Each tool's description says so.

## Quick start

### 1. Create an ITFlow API key

1. Log in to ITFlow as admin.
2. Go to **Admin Settings → API Keys → Create**.
3. Choose the scope (all clients, or one specific client).
4. Copy the **API key** and the **credential password** (shown once).

### 2. Install

```bash
cd itflow-mcp-server
pip install -e .
```

### 3. Configure

```bash
cp .env.example .env
# edit .env:
#   ITFLOW_BASE_URL=https://itflow.example.com
#   ITFLOW_API_KEY=...
#   ITFLOW_API_KEY_PASSWORD=...   (only needed for credentials tools)
#   MCP_API_KEY=...               (only needed for serve-http)
```

Generate the MCP server's own API key:

```bash
itflow-mcp-server gen-key
```

Verify connectivity:

```bash
itflow-mcp-server check
```

### 4. Run

**stdio** (the default, for local MCP clients):

```bash
itflow-mcp-server
# or: itflow-mcp-server serve
```

**streamable HTTP** (for remote access, protected by `MCP_API_KEY`):

```bash
itflow-mcp-server serve-http
# → http://127.0.0.1:8700/mcp   (clients send: Authorization: Bearer <MCP_API_KEY>)
#   http://127.0.0.1:8700/health (unauthenticated liveness probe)
```

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `ITFLOW_BASE_URL` | yes | Base URL of the ITFlow instance, e.g. `https://itflow.example.com` (no trailing slash). |
| `ITFLOW_API_KEY` | yes | API key created in ITFlow (Admin → API Keys). Sent automatically on every call. |
| `ITFLOW_API_KEY_PASSWORD` | for credentials tools | The decryption password shown with the API key. Sent as `api_key_decrypt_password` on `credentials_*` calls. |
| `MCP_API_KEY` | for `serve-http` | API key(s) clients must present to use *this* MCP server. Comma-separated list supported. Clients send `Authorization: Bearer <key>`. |
| `MCP_HTTP_HOST` | no | Bind host for `serve-http` (default `127.0.0.1`). |
| `MCP_HTTP_PORT` | no | Bind port for `serve-http` (default `8700`). |
| `MCP_ALLOWED_HOSTS` | no | Comma-separated `Host` allowlist for the HTTP transport (see note below). |
| `MCP_ALLOWED_ORIGINS` | no | Comma-separated browser `Origin` allowlist for the HTTP transport. |
| `MCP_TOOL_PERMISSIONS` | no | Which tools the AI may use, by what they do to an object: `read` (fetch only), `write` (create/modify), `delete` (remove — dangerous). Comma-separated, e.g. `read,write`. Default (unset): `read`. See [Tool permissions](#tool-permissions). |
| `ITFLOW_VERIFY_SSL` | no | `true` (default) or `false`. Set `false` only for self-signed local test instances. |
| `ITFLOW_TIMEOUT` | no | HTTP timeout in seconds (default `30`). |
| `ITFLOW_MAX_RETRIES` | no | Extra retries on transient failures, 429/5xx (default `2`). |
| `MCP_LOG_LEVEL` | no | `DEBUG`, `INFO`, `WARNING`, `ERROR` (default `INFO`). Logs go to stderr. |
| `MCP_DOTENV` | no | `off` skips reading a `.env` file, so the process uses only the environment it was given. |

A `.env` file in the working directory (or the project root) is loaded
automatically if `python-dotenv` is installed; real environment variables always
win.

**DNS rebinding protection:** when `serve-http` binds to a loopback host the SDK
enables DNS-rebinding protection and only allows `127.0.0.1`/`localhost` Host
headers. Serving from a real hostname? Bind to that interface (e.g.
`MCP_HTTP_HOST=0.0.0.0`) and set `MCP_ALLOWED_HOSTS`/`MCP_ALLOWED_ORIGINS`.

## MCP client configuration

### Claude Desktop / any stdio client

```json
{
  "mcpServers": {
    "itflow": {
      "command": "itflow-mcp-server",
      "env": {
        "ITFLOW_BASE_URL": "https://itflow.example.com",
        "ITFLOW_API_KEY": "your-itflow-api-key",
        "ITFLOW_API_KEY_PASSWORD": "your-decrypt-password"
      }
    }
  }
}
```

(Or point `command` at `python` with `args: ["-m", "itflow_mcp_server"]` and put
the config in a `.env` file.)

### Streamable HTTP client

- URL: `http://<host>:8700/mcp`
- Header: `Authorization: Bearer <MCP_API_KEY>`

```bash
# example with the official mcp CLI / any streamable-HTTP client
export MCP_API_KEY=itflow-mcp-xxxx
```

## Docker

A production `Dockerfile` (multi-stage, non-root, slim) and `docker-compose.yml`
are included. The container serves streamable HTTP on port `8700` by default.

```bash
# 1. configure (same variables as above)
cp .env.example .env   # fill in ITFLOW_BASE_URL, ITFLOW_API_KEY, MCP_API_KEY, ...

# 2. build and run
docker compose up -d --build

# 3. verify
curl http://localhost:8700/health
# → {"status": "ok", "server": "itflow-mcp-server", "version": "1.0.0"}
```

MCP clients connect to `http://<host>:8700/mcp` with
`Authorization: Bearer <MCP_API_KEY>`.

`docker-compose.yml` passes every environment variable through from `.env`
(required ones fail fast with a clear message if unset) and applies container
hardening: non-root user, `cap_drop: ALL`, `no-new-privileges`, read-only root
filesystem, bounded log files, and a `/health`-based healthcheck.

Running without compose:

```bash
docker build -t itflow-mcp-server .
docker run --rm -d --name itflow-mcp -p 8700:8700 --env-file .env \
  -e MCP_HTTP_HOST=0.0.0.0 itflow-mcp-server
```

**Serving behind a real hostname:** DNS-rebinding protection auto-enables for
loopback binds. For a public hostname, set `MCP_ALLOWED_HOSTS` (and
`MCP_ALLOWED_ORIGINS` for browser clients) in `.env`; see the variable table
above. Terminate TLS at a reverse proxy (Caddy/Traefik/nginx) in front of the
container; the server itself speaks plain HTTP.

**stdio in a container** (for MCP clients that spawn processes):

```bash
docker run --rm -i --env-file .env itflow-mcp-server serve
```

## Development

```bash
pip install -e ".[dev]"
pytest            # unit tests (mocked ITFlow) + end-to-end tests

The end-to-end tests start the server with `MCP_DOTENV=off`, so a `.env` you keep
for your own instance cannot change what a test asserts.
```

The end-to-end suite spawns the real server (stdio and HTTP) against a bundled
mock ITFlow instance (`tests/mock_itflow.py`) that implements the documented
response contract, so no live ITFlow is needed. One test walks the read tools and
asserts that each one whose endpoint demands a filter names that filter, so the
instruction cannot go missing by accident.

## Project layout

```
itflow_mcp_server/
├── __init__.py      # package metadata
├── __main__.py      # CLI: serve, serve-http, gen-key, check
├── config.py        # environment variable handling
├── itflow.py        # async ITFlow v1 API client (httpx)
├── server.py        # MCPServer + tool generation + HTTP auth
└── specs.py         # declarative spec of every ITFlow module/function
tests/
├── mock_itflow.py   # mock ITFlow v1 API for tests
├── test_itflow.py   # client unit tests
└── test_e2e.py      # full server tests (stdio + HTTP)
```

## Security notes

- The ITFlow API key and the MCP API key are only ever read from the
  environment. They are never logged and never a tool parameter.
- `MCP_API_KEY` comparison is constant-time (`hmac.compare_digest`).
- Use HTTPS for ITFlow and for anything beyond localhost; rotate both keys
  regularly (ITFlow docs recommend monthly for ITFlow keys).
- Scope ITFlow keys to a single client where possible; the MCP server respects
  whatever scope the key has.
- `MCP_TOOL_PERMISSIONS` is the first line of defense: the AI only ever sees
  the tools you allow (read-only by default). It complements, not replaces,
  ITFlow's own API-key scoping — use both.

## License

Distributed under the [MIT License](LICENSE). See the `LICENSE` file for full
terms.
