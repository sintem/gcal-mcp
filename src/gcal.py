# Copyright (c) 2026 LIAM Team
# SPDX-License-Identifier: MIT

"""Google Calendar tools using LIAM OAuth (doitliam.com).

This MCP server is provided by LIAM and uses Dedalus DAuth + LIAM OAuth to access
the Google Calendar API on behalf of the user.
"""

import json
import os
from typing import Any
from urllib.parse import urlencode

from mcp.types import TextContent, Tool

from dedalus_mcp.types import ToolAnnotations

from dedalus_mcp import HttpMethod, HttpRequest, get_context, tool
from dedalus_mcp.auth import Connection, SecretKeys


# Google Calendar API base URL (override if needed)
GCAL_API_URL = os.getenv("GCAL_API_URL", "https://www.googleapis.com/calendar/v3")

# Connection to Calendar API (token is provided via DAuth or LIAM OAuth)
gcal = Connection(
    name="gcal-mcp",
    secrets=SecretKeys(api_key="LIAM_ACCESS_TOKEN"),
    base_url=GCAL_API_URL,
    auth_header_format="Bearer {api_key}",
)


CalendarResult = list[TextContent]


async def _req(method: HttpMethod, path: str, body: dict | None = None) -> CalendarResult:
    """Make a Calendar API request and return JSON as TextContent."""
    ctx = get_context()
    resp = await ctx.dispatch("gcal-mcp", HttpRequest(method=method, path=path, body=body))
    if resp.success:
        data = resp.response.body or {}
        return [TextContent(type="text", text=json.dumps(data, indent=2))]
    error = resp.error.message if resp.error else "Request failed"
    return [TextContent(type="text", text=json.dumps({"error": error}, indent=2))]


def _build_query(params: list[tuple[str, object]]) -> str:
    """Build a URL-encoded query string from key/value pairs."""
    filtered: list[tuple[str, object]] = []
    for key, value in params:
        if value in ("", None, False):
            continue
        if isinstance(value, bool):
            value = "true" if value else "false"
        filtered.append((key, value))
    return urlencode(filtered, doseq=True)


# -----------------------------------------------------------------------------
# Calendar List Tools
# -----------------------------------------------------------------------------


@tool(
    description="List calendars in the user's calendar list.",
    tags=["calendar", "read"],
    annotations=ToolAnnotations(readOnlyHint=True),
)
async def gcal_list_calendars(
    min_access_role: str = "",
    max_results: int = 100,
    page_token: str = "",
    show_deleted: bool = False,
    show_hidden: bool = False,
    sync_token: str = "",
) -> CalendarResult:
    """List calendars in the user's calendar list."""
    params = [
        ("minAccessRole", min_access_role),
        ("maxResults", max_results),
        ("pageToken", page_token),
        ("showDeleted", show_deleted),
        ("showHidden", show_hidden),
        ("syncToken", sync_token),
    ]
    query = _build_query(params)
    path = "/users/me/calendarList"
    if query:
        path = f"{path}?{query}"
    return await _req(HttpMethod.GET, path)


@tool(
    description="Get a calendar list entry by calendar ID.",
    tags=["calendar", "read"],
    annotations=ToolAnnotations(readOnlyHint=True),
)
async def gcal_get_calendar_list_entry(calendar_id: str) -> CalendarResult:
    """Get a calendar list entry."""
    return await _req(HttpMethod.GET, f"/users/me/calendarList/{calendar_id}")


# -----------------------------------------------------------------------------
# Calendar Tools
# -----------------------------------------------------------------------------


@tool(
    description="Get a calendar's metadata by calendar ID.",
    tags=["calendar", "read"],
    annotations=ToolAnnotations(readOnlyHint=True),
)
async def gcal_get_calendar(calendar_id: str) -> CalendarResult:
    """Get calendar metadata."""
    return await _req(HttpMethod.GET, f"/calendars/{calendar_id}")


@tool(
    description="Create a new calendar.",
    tags=["calendar", "write"],
    annotations=ToolAnnotations(readOnlyHint=False),
)
async def gcal_create_calendar(
    summary: str,
    description: str = "",
    time_zone: str = "",
) -> CalendarResult:
    """Create a new calendar."""
    body: dict[str, Any] = {"summary": summary}
    if description:
        body["description"] = description
    if time_zone:
        body["timeZone"] = time_zone
    return await _req(HttpMethod.POST, "/calendars", body)


@tool(
    description="Update a calendar's metadata (partial update).",
    tags=["calendar", "write"],
    annotations=ToolAnnotations(readOnlyHint=False),
)
async def gcal_update_calendar(
    calendar_id: str,
    summary: str = "",
    description: str = "",
    time_zone: str = "",
) -> CalendarResult:
    """Update a calendar."""
    body: dict[str, Any] = {}
    if summary:
        body["summary"] = summary
    if description:
        body["description"] = description
    if time_zone:
        body["timeZone"] = time_zone
    if not body:
        return [TextContent(type="text", text=json.dumps({"error": "No fields to update"}, indent=2))]
    return await _req(HttpMethod.PATCH, f"/calendars/{calendar_id}", body)


@tool(
    description="Delete a calendar.",
    tags=["calendar", "write"],
    annotations=ToolAnnotations(readOnlyHint=False),
)
async def gcal_delete_calendar(calendar_id: str) -> CalendarResult:
    """Delete a calendar."""
    return await _req(HttpMethod.DELETE, f"/calendars/{calendar_id}")


# -----------------------------------------------------------------------------
# Event Tools
# -----------------------------------------------------------------------------


@tool(
    description="List events on a calendar with optional filters.",
    tags=["event", "read"],
    annotations=ToolAnnotations(readOnlyHint=True),
)
async def gcal_list_events(
    calendar_id: str = "primary",
    time_min: str = "",
    time_max: str = "",
    query: str = "",
    max_results: int = 50,
    page_token: str = "",
    single_events: bool = True,
    order_by: str = "",
    show_deleted: bool = False,
    time_zone: str = "",
) -> CalendarResult:
    """List events from a calendar."""
    params = [
        ("timeMin", time_min),
        ("timeMax", time_max),
        ("q", query),
        ("maxResults", max_results),
        ("pageToken", page_token),
        ("singleEvents", single_events),
        ("orderBy", order_by),
        ("showDeleted", show_deleted),
        ("timeZone", time_zone),
    ]
    query_str = _build_query(params)
    path = f"/calendars/{calendar_id}/events"
    if query_str:
        path = f"{path}?{query_str}"
    return await _req(HttpMethod.GET, path)


@tool(
    description="Get a specific event by ID.",
    tags=["event", "read"],
    annotations=ToolAnnotations(readOnlyHint=True),
)
async def gcal_get_event(calendar_id: str, event_id: str) -> CalendarResult:
    """Get an event by ID."""
    return await _req(HttpMethod.GET, f"/calendars/{calendar_id}/events/{event_id}")


@tool(
    description="Create a new event on a calendar.",
    tags=["event", "write"],
    annotations=ToolAnnotations(readOnlyHint=False),
)
async def gcal_create_event(
    calendar_id: str = "primary",
    event: dict[str, Any] | None = None,
    send_updates: str = "",
    conference_data_version: int | None = None,
) -> CalendarResult:
    """Create an event."""
    if not event:
        return [TextContent(type="text", text=json.dumps({"error": "Missing event payload"}, indent=2))]
    params = [
        ("sendUpdates", send_updates),
        ("conferenceDataVersion", conference_data_version),
    ]
    query_str = _build_query(params)
    path = f"/calendars/{calendar_id}/events"
    if query_str:
        path = f"{path}?{query_str}"
    return await _req(HttpMethod.POST, path, event)


@tool(
    description="Update an existing event (partial update).",
    tags=["event", "write"],
    annotations=ToolAnnotations(readOnlyHint=False),
)
async def gcal_update_event(
    calendar_id: str,
    event_id: str,
    event: dict[str, Any] | None = None,
    send_updates: str = "",
    conference_data_version: int | None = None,
) -> CalendarResult:
    """Update an event."""
    if not event:
        return [TextContent(type="text", text=json.dumps({"error": "Missing event payload"}, indent=2))]
    params = [
        ("sendUpdates", send_updates),
        ("conferenceDataVersion", conference_data_version),
    ]
    query_str = _build_query(params)
    path = f"/calendars/{calendar_id}/events/{event_id}"
    if query_str:
        path = f"{path}?{query_str}"
    return await _req(HttpMethod.PATCH, path, event)


@tool(
    description="Delete an event from a calendar.",
    tags=["event", "write"],
    annotations=ToolAnnotations(readOnlyHint=False),
)
async def gcal_delete_event(
    calendar_id: str,
    event_id: str,
    send_updates: str = "",
) -> CalendarResult:
    """Delete an event."""
    params = [("sendUpdates", send_updates)]
    query_str = _build_query(params)
    path = f"/calendars/{calendar_id}/events/{event_id}"
    if query_str:
        path = f"{path}?{query_str}"
    return await _req(HttpMethod.DELETE, path)


@tool(
    description="Quick-add an event from natural language text.",
    tags=["event", "write"],
    annotations=ToolAnnotations(readOnlyHint=False),
)
async def gcal_quick_add(
    text: str,
    calendar_id: str = "primary",
    send_updates: str = "",
) -> CalendarResult:
    """Quick-add an event."""
    params = [("text", text), ("sendUpdates", send_updates)]
    query_str = _build_query(params)
    path = f"/calendars/{calendar_id}/events/quickAdd"
    if query_str:
        path = f"{path}?{query_str}"
    return await _req(HttpMethod.POST, path)


@tool(
    description="List instances for a recurring event.",
    tags=["event", "read"],
    annotations=ToolAnnotations(readOnlyHint=True),
)
async def gcal_list_event_instances(
    calendar_id: str,
    event_id: str,
    max_results: int = 50,
    page_token: str = "",
    time_min: str = "",
    time_max: str = "",
    show_deleted: bool = False,
    time_zone: str = "",
) -> CalendarResult:
    """List instances of a recurring event."""
    params = [
        ("maxResults", max_results),
        ("pageToken", page_token),
        ("timeMin", time_min),
        ("timeMax", time_max),
        ("showDeleted", show_deleted),
        ("timeZone", time_zone),
    ]
    query_str = _build_query(params)
    path = f"/calendars/{calendar_id}/events/{event_id}/instances"
    if query_str:
        path = f"{path}?{query_str}"
    return await _req(HttpMethod.GET, path)


# -----------------------------------------------------------------------------
# Other Tools
# -----------------------------------------------------------------------------


@tool(
    description="Query free/busy information across calendars.",
    tags=["freebusy", "read"],
    annotations=ToolAnnotations(readOnlyHint=True),
)
async def gcal_freebusy(
    time_min: str,
    time_max: str,
    calendar_ids: list[str],
    time_zone: str = "",
) -> CalendarResult:
    """Query free/busy across calendars."""
    body: dict[str, Any] = {
        "timeMin": time_min,
        "timeMax": time_max,
        "items": [{"id": cid} for cid in calendar_ids],
    }
    if time_zone:
        body["timeZone"] = time_zone
    return await _req(HttpMethod.POST, "/freeBusy", body)


@tool(
    description="List Calendar color definitions.",
    tags=["colors", "read"],
    annotations=ToolAnnotations(readOnlyHint=True),
)
async def gcal_list_colors() -> CalendarResult:
    """List colors."""
    return await _req(HttpMethod.GET, "/colors")


@tool(
    description="List user settings.",
    tags=["settings", "read"],
    annotations=ToolAnnotations(readOnlyHint=True),
)
async def gcal_list_settings() -> CalendarResult:
    """List settings."""
    return await _req(HttpMethod.GET, "/users/me/settings")


@tool(
    description="Get a specific user setting by ID.",
    tags=["settings", "read"],
    annotations=ToolAnnotations(readOnlyHint=True),
)
async def gcal_get_setting(setting: str) -> CalendarResult:
    """Get a user setting by ID."""
    return await _req(HttpMethod.GET, f"/users/me/settings/{setting}")


# -----------------------------------------------------------------------------
# Export
# -----------------------------------------------------------------------------

gcal_tools: list[Tool] = [
    # Calendar list
    gcal_list_calendars,
    gcal_get_calendar_list_entry,
    # Calendars
    gcal_get_calendar,
    gcal_create_calendar,
    gcal_update_calendar,
    gcal_delete_calendar,
    # Events
    gcal_list_events,
    gcal_get_event,
    gcal_create_event,
    gcal_update_event,
    gcal_delete_event,
    gcal_quick_add,
    gcal_list_event_instances,
    # Other
    gcal_freebusy,
    gcal_list_colors,
    gcal_list_settings,
    gcal_get_setting,
]
