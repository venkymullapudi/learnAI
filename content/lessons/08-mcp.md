title: Model Context Protocol
group: Agents
summary: Exposing tools and data to agents through MCP, with schemas, permissions and error contracts.

## What MCP solves

Without a standard, every application needs its own connector to every system. The Model Context Protocol defines one interface based on JSON-RPC, so a tool written once works in any compatible client.

- A **host** is the AI application. It runs one **client** per connection to a **server**.
- Servers offer **tools** (actions the model can call), **resources** (data the application can read) and **prompts** (templates a user can pick).
- Transports are **stdio** for local processes and **Streamable HTTP** for remote servers. The older HTTP+SSE transport is deprecated.

## The stateless revision

The [2026-07-28 revision](https://modelcontextprotocol.io/specification/2026-07-28/changelog) changed the protocol substantially. Many tutorials still describe the older design.

| Before | From 2026-07-28 |
|---|---|
| `initialize` handshake | Each request carries its protocol version and client capabilities in `_meta` |
| `Mcp-Session-Id` header | No protocol sessions. The server returns an explicit handle, passed back as a tool argument |
| Server sends requests to the client | Server returns `input_required`, and the client retries with the answers |
| Resume a stream with `Last-Event-ID` | Removed. Send a new request |
| Cancel with a notification over HTTP | Closing the response stream cancels the request |
| Roots, sampling and logging features | Deprecated |

Servers must also implement `server/discover`, and list results carry a freshness hint (`ttlMs`) and a cache scope. The practical result is that any replica behind an ordinary load balancer can serve any request. Check which revision your SDK and clients support before you rely on these features.

## A tool contract

```json
{
  "name": "search_incidents",
  "description": "Find past incidents by symptom. Read-only. Use before proposing a fix. Returns at most 10 summaries; call get_incident for details.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "symptom": { "type": "string", "minLength": 3, "maxLength": 200 },
      "service": { "type": "string", "description": "Exact service name, if known" },
      "limit":   { "type": "integer", "minimum": 1, "maximum": 10, "default": 5 }
    },
    "required": ["symptom"],
    "additionalProperties": false
  },
  "annotations": { "readOnlyHint": true }
}
```

Annotations are hints from the server. A client must not treat them as a security control when it does not trust the server.

### Two kinds of error

- A **protocol error** means the request itself was wrong, such as an unknown method.
- A **tool error** is a normal result with `isError: true`. The model sees it, so explain what to do next: "Service `paymnts` not found. Closest match: `payments`."

Never put stack traces, credentials or internal hostnames in either.

## Permissions

Remote servers use OAuth. The server validates that each token was issued *for it* (the audience), and checks scopes for each tool.

- **Never pass the client's token through** to a downstream API. Exchange it for a new one with the right audience.
- Act as the user, with the user's permissions, rather than through one powerful service account.
- Grant read scopes first and request more only when an action needs them.
- Log who called which tool, with which arguments, and what was decided.

## Risks specific to tool servers

- **Tool poisoning**: a description contains hidden instructions. Review and pin third-party servers, and alert when a definition changes.
- **Injection through results**: a fetched page tells the model to act. Treat results as data, and require approval for consequential actions.
- **Name collisions**: two servers offer `search`. Prefix names by server.
- **Too many tools**: definitions fill the context and selection gets worse. Load tools on demand.

## MCP and A2A

MCP connects an agent to tools and data. **A2A** (Agent2Agent) lets independent agents discover each other and exchange tasks. If the remote side is a function with a schema, use MCP. If it is an autonomous agent with its own long-running task state, consider A2A.

Q: How is an MCP tool different from a REST endpoint?
A: The caller is a model choosing from descriptions, so naming, constraints and corrective errors matter more. Results should be compact because they consume context. The security model also differs: arguments may have been influenced by untrusted text, so the server must authorise every call independently.

Q: How would you expose a large internal API through MCP?
A: I would not mirror it. I would find the five or ten tasks people need, build a tool for each, separate reads from writes, and evaluate whether agents choose the right tool on realistic requests.

## Practice

Write a server with one read tool and one write tool. Give a colleague only the tool descriptions and ask what each does. Rewrite until they are right.
