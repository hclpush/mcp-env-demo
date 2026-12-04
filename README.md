# mcp-env-demo

A **fake** MCP server that shows how `${VAR}` expansion works in a shared `.mcp.json`.
It uses only the Python standard library and makes no network calls. Never use a real token with it.

## What the `client-onboarding` server is for

A team onboards new clients. This server lets Claude answer "where are we with this
client, and what happens next?" without anyone opening the CRM.

| | |
|---|---|
| **Server** | `client-onboarding` |
| **Tool** | `get_onboarding_status` |
| **Input** | A client name: `Bluebird Bakery` or `Maple Dental` (both made up) |
| **Returns** | The onboarding checklist and the next step |
| **Needs** | A CRM API key. Each team member uses their own |

## Files

| File | What it is |
|---|---|
| `.mcp.json` | The shared team config. Holds variable **names** only |
| `server.py` | The fake server and its made-up client records |
| `.env.example` | A template for your own `.env`. Safe to commit: it holds a fake placeholder |
| `examples/mcp.bad.json` | What **not** to do: a key typed straight into the config |

## Try it

You need Python 3 and Claude Code. Run these from the repository root.

```bash
export ONBOARDING_TOKEN=fake-my-key-1234
```

```bash
claude
```

Approve the `client-onboarding` server when asked, then type:

```text
Use the client-onboarding get_onboarding_status tool for Bluebird Bakery and show me exactly what it returns.
```

## Or keep the value in a `.env` file

Claude Code doesn't load `.env` by itself to fill in `${ONBOARDING_TOKEN}`. Load it into
your terminal first (Mac or Linux).

Copy the template, then put your own fake key in `.env`:

```bash
cp .env.example .env
```

Load it into this terminal tab:

```bash
set -a; source .env; set +a
```

Check it, then start Claude Code in the same tab:

```bash
printenv ONBOARDING_TOKEN
```

```bash
claude
```

`.env` is in `.gitignore`. `.mcp.json` doesn't change: it still asks for `${ONBOARDING_TOKEN}`.

## The two forms

| In `.mcp.json` | Meaning |
|---|---|
| `${ONBOARDING_TOKEN}` | Use the value of `ONBOARDING_TOKEN` on this machine |
| `${STAFF_NAME:-guest}` | Use `STAFF_NAME` if it is set, otherwise `guest` |

Docs: https://code.claude.com/docs/en/mcp#environment-variable-expansion-in-mcp-json

## The same idea for a remote server

Not run in this demo. It shows where the variable goes in a header:

```json
{
  "mcpServers": {
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/",
      "headers": { "Authorization": "Bearer ${GITHUB_TOKEN}" }
    }
  }
}
```
