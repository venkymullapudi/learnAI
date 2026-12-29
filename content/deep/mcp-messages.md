title: MCP on the wire
lessons: 08
summary: The messages of the stateless protocol: discovery, a tool call, a request for more input, and safe retries.

This page follows the [2026-07-28 specification](https://modelcontextprotocol.io/specification/2026-07-28). SDKs normally build these messages. Knowing them helps when you read logs or debug a gateway.

## A tool call over HTTP

```text
POST /mcp
Mcp-Method: tools/call
Mcp-Name: refund_order
```

```json
{
  "jsonrpc": "2.0",
  "id": 7,
  "method": "tools/call",
  "params": {
    "name": "refund_order",
    "arguments": { "order_id": "A7", "amount": 40 },
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientCapabilities": { "elicitation": {} }
    }
  }
}
```

The body carries everything the server needs, so any replica can answer. The two headers repeat the method and tool name, which lets a gateway route or limit calls without parsing the body. Other transport headers are left out here.

## When the server needs an answer

Earlier versions let the server send its own request to the client. Now it returns an *interim result*:

```json
{
  "jsonrpc": "2.0",
  "id": 7,
  "result": {
    "resultType": "input_required",
    "inputRequests": {
      "confirm": {
        "method": "elicitation/create",
        "params": {
          "mode": "form",
          "message": "Refund 40 for order A7?",
          "requestedSchema": {
            "type": "object",
            "properties": { "ok": { "type": "boolean" } },
            "required": ["ok"]
          }
        }
      }
    },
    "requestState": "opaque-signed-value"
  }
}
```

The client asks the user, then sends the original call again with a **new** `id`, the answers and the unchanged `requestState`:

```json
{
  "jsonrpc": "2.0",
  "id": 8,
  "method": "tools/call",
  "params": {
    "name": "refund_order",
    "arguments": { "order_id": "A7", "amount": 40 },
    "inputResponses": {
      "confirm": { "action": "accept", "content": { "ok": true } }
    },
    "requestState": "opaque-signed-value"
  }
}
```

The required `_meta` fields are omitted from this second example to keep it short.

`requestState` passes through the client, so the server must treat it as untrusted. Sign it, give it an expiry, and bind it to the user and the original arguments. Otherwise a client could confirm 40 and submit 4,000.

This is a confirmation by the *client's user*. If a different person must approve, or it may take days, create a pending request in your own system and return its ID.

## State across calls

There is no protocol session. A tool that needs continuity returns a handle:

```text
open_report(name)          → { "report_id": "r_81" }
add_section(report_id, …)  → …
publish(report_id)         → …
```

Check on *every* call that this user owns the handle. A guessed ID must not work.

## Lost responses

A broken connection loses the response, and streams can no longer be resumed. The tool may already have run. The annotations `readOnlyHint` and `idempotentHint` help a client that trusts the server decide whether to retry. For a write, accept an explicit idempotency key as an argument and return the earlier result for a repeat.

## Reading an error

| Symptom | Likely cause |
|---|---|
| 404 for a method | The server does not implement it |
| 400 | A required `_meta` field or capability is missing |
| Unsupported protocol version | Client and server share no revision |
| Result with `isError: true` | The tool ran and failed. The model should see this |
| 401 or 403 | Wrong audience, or missing scope |

## Check yourself

Why should a server return its tools in a stable order? Tool definitions are placed near the start of the prompt. A changing order would invalidate the model's cached prefix on every request.
