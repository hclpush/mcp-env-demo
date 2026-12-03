# mcp-env-demo

A **fake** MCP server that shows how `${VAR}` expansion works in a shared `.mcp.json`.
It needs no packages and makes no network calls. Never use a real token with it.

## Files

| File | What it is |
|---|---|
| `.mcp.json` | The shared team config. Holds variable **names** only |
| `server.mjs` | The fake server. One tool, `check_key`, reports what it received |
| `examples/mcp.bad.json` | What **not** to do: a key typed straight into the config |

## Try it

You need Node.js and Claude Code. Run these from the repository root.

```bash
export RECIPE_TOKEN=fake-my-key-1234
```

```bash
claude
```

Approve the `recipe-book` server when asked, then type:

```text
Use the recipe-book check_key tool and show me exactly what it returns.
```

## The two forms

| In `.mcp.json` | Meaning |
|---|---|
| `${RECIPE_TOKEN}` | Use the value of `RECIPE_TOKEN` on this machine |
| `${COOK_NAME:-guest}` | Use `COOK_NAME` if it is set, otherwise `guest` |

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
