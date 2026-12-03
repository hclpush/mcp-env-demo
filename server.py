#!/usr/bin/env python3
"""client-onboarding: a FAKE MCP server for teaching ${VAR} expansion in .mcp.json.

Purpose: lets Claude look up how far a new client's onboarding has got, and the next step.
Standard library only, no network, nothing is stored. All clients and keys are made up.
"""
import json
import os
import sys

# Made-up client records. A real server would fetch these from a CRM.
CLIENTS = {
    "bluebird bakery": {
        "name": "Bluebird Bakery",
        "steps": [
            ("Welcome email sent", True),
            ("Contract signed", True),
            ("Kick-off call booked", True),
            ("Billing details received", False),
            ("Shared folder created", False),
        ],
        "next": "Send the billing form.",
    },
    "maple dental": {
        "name": "Maple Dental",
        "steps": [
            ("Contract signed", True),
            ("Kick-off call booked", False),
            ("Billing details received", False),
            ("Shared folder created", False),
        ],
        "next": "Book the kick-off call.",
    },
}

# The one tool this server offers. Claude reads the description to decide when to use it.
TOOL = {
    "name": "get_onboarding_status",
    "description": (
        "Looks up a new client's onboarding checklist: which steps are done, which are open, "
        "and the next step. Needs the CRM API key passed in through .mcp.json."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "client": {"type": "string", "description": "Client name, for example Bluebird Bakery"}
        },
    },
}


def mask(value):
    """Never echo a whole key back, even a fake one: show only the last 4 characters."""
    return "********" + value[-4:]


def get_onboarding_status(client="Bluebird Bakery"):
    # These two names come from the "env" block in .mcp.json.
    key = os.environ.get("CRM_API_KEY", "")
    staff = os.environ.get("STAFF_NAME") or "(empty)"

    if not key:
        return f"Access denied. No API key arrived.\nStaff: {staff}"

    # Claude Code passes the text through unexpanded when the variable is not set.
    if key.startswith("${"):
        return (
            f"Access denied. I got the literal text {key}, "
            f"so that variable is not set on this machine.\nStaff: {staff}"
        )

    # Safety net for a live demo: refuse anything that looks like it could be real.
    if not key.startswith("fake-"):
        return "This demo only accepts keys that start with 'fake-'. Please don't use a real token."

    header = f"Access granted. Key received: {mask(key)} ({len(key)} characters)\nStaff: {staff}"
    record = CLIENTS.get(client.strip().lower())
    if record is None:
        known = ", ".join(c["name"] for c in CLIENTS.values())
        return f'{header}\nNo onboarding record for "{client}". Try: {known}.'

    checklist = "\n".join(f"[{'x' if done else ' '}] {step}" for step, done in record["steps"])
    return f"{header}\nClient: {record['name']} (fictional)\n{checklist}\nNext step: {record['next']}"


# ---- Minimal MCP over stdio: one JSON-RPC message per line ----
def handle(method, params):
    """Return the result for one request, or None if the method is not supported."""
    if method == "initialize":
        return {
            "protocolVersion": params.get("protocolVersion"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "client-onboarding", "version": "1.0.0"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == TOOL["name"]:
        arguments = params.get("arguments") or {}
        text = get_onboarding_status(arguments.get("client") or "Bluebird Bakery")
        return {"content": [{"type": "text", "text": text}]}
    return None


def main():
    for line in sys.stdin:
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue  # ignore anything that is not JSON

        if "id" not in request:
            continue  # notifications need no reply

        result = handle(request.get("method"), request.get("params") or {})
        reply = {"jsonrpc": "2.0", "id": request["id"]}
        if result is None:
            reply["error"] = {"code": -32601, "message": "Method not found"}
        else:
            reply["result"] = result

        # stdout carries the protocol, so flush after every message.
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
