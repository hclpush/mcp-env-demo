#!/usr/bin/env node
// recipe-book: a FAKE MCP server for teaching ${VAR} expansion in .mcp.json.
// No dependencies, no network, nothing is stored. It only reports what it was given.
import { createInterface } from "node:readline";

// The one tool this server offers.
const TOOL = {
  name: "check_key",
  description:
    "Checks the kitchen key this recipe-book server received from .mcp.json. " +
    "Returns a masked key and the cook's name. Use it to confirm environment variable expansion.",
  inputSchema: { type: "object", properties: {} },
};

// Never echo a whole key back, even a fake one: show only the last 4 characters.
const mask = (value) => "********" + value.slice(-4);

function checkKey() {
  // These two names come from the "env" block in .mcp.json.
  const key = process.env.KITCHEN_KEY;
  const cook = process.env.COOK_NAME || "(empty)";

  if (!key) return `Door stays locked. No key arrived.\nCook: ${cook}`;

  // Claude Code passes the text through unexpanded when the variable is not set.
  if (key.startsWith("${")) {
    return `Door stays locked. I got the literal text ${key}, so that variable is not set on this machine.\nCook: ${cook}`;
  }

  // Safety net for a live demo: refuse anything that looks like it could be real.
  if (!key.startsWith("fake-")) {
    return "This demo only accepts keys that start with 'fake-'. Please don't use a real token.";
  }

  return `Door open. Key received: ${mask(key)} (${key.length} characters)\nCook: ${cook}`;
}

// ---- Minimal MCP over stdio: one JSON-RPC message per line ----
const send = (message) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...message }) + "\n");

createInterface({ input: process.stdin }).on("line", (line) => {
  let request;
  try {
    request = JSON.parse(line);
  } catch {
    return; // ignore anything that is not JSON
  }

  const { id, method, params } = request;
  if (id === undefined) return; // notifications need no reply

  if (method === "initialize") {
    send({
      id,
      result: {
        protocolVersion: params.protocolVersion,
        capabilities: { tools: {} },
        serverInfo: { name: "recipe-book", version: "1.0.0" },
      },
    });
  } else if (method === "ping") {
    send({ id, result: {} });
  } else if (method === "tools/list") {
    send({ id, result: { tools: [TOOL] } });
  } else if (method === "tools/call" && params.name === TOOL.name) {
    send({ id, result: { content: [{ type: "text", text: checkKey() }] } });
  } else {
    send({ id, error: { code: -32601, message: "Method not found" } });
  }
});
