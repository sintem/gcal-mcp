# LIAM Google Calendar MCP

Provided by LIAM (`doitliam.com`). This MCP server gives Google Calendar access using LIAM OAuth and Dedalus DAuth.

**Hosted on Dedalus**: `sintem/gcal-mcp`

## Auth Flow (DAuth + LIAM OAuth)

1. Client connects to the MCP server on Dedalus.
2. Dedalus DAuth handles MCP authorization; if the Calendar connection is not yet authorized, the client receives a `connect_url` to start OAuth.
3. User completes LIAM OAuth (and Google consent) in the browser.
4. Dedalus AS stores the LIAM OAuth access token and issues a JWT containing connection handles (`ddls:connections`).
5. The MCP server uses Dedalus dispatch + the connection handle to call the Google Calendar API.

## Tools

| Tool | Description |
|------|-------------|
| `gcal_list_calendars` | List calendars in the user's calendar list |
| `gcal_get_calendar_list_entry` | Get a calendar list entry by calendar ID |
| `gcal_get_calendar` | Get a calendar's metadata |
| `gcal_create_calendar` | Create a new calendar |
| `gcal_update_calendar` | Update a calendar |
| `gcal_delete_calendar` | Delete a calendar |
| `gcal_list_events` | List events on a calendar |
| `gcal_get_event` | Get a specific event |
| `gcal_create_event` | Create a new event |
| `gcal_update_event` | Update an event |
| `gcal_delete_event` | Delete an event |
| `gcal_quick_add` | Quick-add an event from natural language |
| `gcal_list_event_instances` | List instances for a recurring event |
| `gcal_freebusy` | Query free/busy across calendars |
| `gcal_list_colors` | List Calendar color definitions |
| `gcal_list_settings` | List user settings |
| `gcal_get_setting` | Get a specific user setting |

Smoke tools (debug):

| Tool | Description |
|------|-------------|
| `smoke_echo` | Echo input (sanity check) |
| `smoke_info` | Server info (sanity check) |

## Event Query Notes

- `calendar_id` defaults to `primary` for the signed-in user.
- `time_min` / `time_max` should be RFC3339 timestamps, e.g. `2025-02-01T00:00:00Z`.
- `q` supports free-text search across events.

## Setup

### 1. Environment

Create `.env`:
```bash
# Required
DEDALUS_API_KEY=dsk-live-your-key

# Optional (defaults shown)
DEDALUS_API_URL=https://api.dedaluslabs.ai
DEDALUS_AS_URL=https://as.dedaluslabs.ai

# MCP server slug (LIAM hosted or your own)
MCP_SERVER=sintem/gcal-mcp

# Google Calendar API base URL (optional override)
GCAL_API_URL=https://www.googleapis.com/calendar/v3

# Optional: direct LIAM OAuth token for local testing
LIAM_ACCESS_TOKEN=liam-oauth-access-token
```

### 2. Install

```bash
cd gcal-liam-mcp
uv sync --all-extras
```

### 3. Deploy to Dedalus

```bash
dedalus deploy
```

### 4. Test locally

OAuth (recommended, uses DAuth + LIAM OAuth):
```bash
python src/_client.py
```

Manual LIAM token (advanced/testing only):
```bash
# Interactive mode
python run.py

# Single query
python run.py "list my upcoming events"
```

## Project Structure

```
gcal-liam-mcp/
├── run.py            # Local test client with LIAM token
├── src/
│   ├── main.py       # MCP server (Dedalus entrypoint)
│   ├── gcal.py       # Tools (modular version)
│   ├── server.py     # Server config
│   └── _client.py    # OAuth/DAuth client example
├── pyproject.toml
├── .env.example
└── README.md
```

## License

MIT
