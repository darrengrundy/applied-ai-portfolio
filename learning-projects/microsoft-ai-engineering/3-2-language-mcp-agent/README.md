# Text Analysis Agent with the Azure Language MCP Server (AI-103 Lab 3.2)

> Connect a Foundry agent to the Azure Language in Foundry Tools MCP server, then use it from the playground and a Python client to find and redact PII.

## Project status

**Status:** Complete - tool approval handled per call rather than the lab's auto-approve setting

**Context:** Microsoft AI-103 exercise 3.2 (lab guide episode 16)

**Lab run:** Set up 19 December 2026; agent tool calls failed that day with HTTP 400 `tool_user_error`. Re-diagnosed and completed 26 December 2026, own Azure subscription.

## Problem

Agents need dependable text-analysis tools (entity recognition, PII redaction, sentiment) rather than relying on the model to guess. The lab exposes Azure Language as an MCP server that an agent can call.

## Solution

`Text-Analysis-Agent` (gpt-5-mini) in the Foundry project has a remote MCP tool connected to the Azure Language MCP endpoint (`/language/mcp?api-version=2025-11-15-preview`), which signs in with the project's managed identity. The completed `text-agent.py` calls the agent through the project's OpenAI-compatible Responses API. It also approves each Language tool call in code and denies any other tool.

## Architecture

User prompt -> Python client (azure-ai-projects, Entra ID) -> Foundry agent (agent_reference) -> MCP tool call (approval request -> approved by client) -> Azure Language MCP server -> PII entities and redacted text -> agent answer.

## Technologies

- Microsoft Foundry Agent Service (new Foundry), gpt-5-mini
- Azure Language in Foundry Tools MCP server (2025-11-15-preview, 11 tools)
- Python, azure-ai-projects 2.12.0, azure-identity

## Key capabilities

- Catalog MCP connection authenticated with the project managed identity (no keys)
- Human-in-the-loop tool approval, in the playground (Approve once) and in code
- PII detection and character-mask redaction through `redact_pii_from_text`

## Repository structure

This page records the run. Code remains in the local lab workspace. The agent definition and raw responses are not published.

## Setup

Requires a Foundry project in a supported region, the Azure Language MCP tool connected to the project, an agent with that tool attached, and an Azure CLI sign-in. Settings are FOUNDRY_ENDPOINT and AGENT_NAME.

## Demonstration

| Run | Tool call | Result |
|---|---|---|
| Playground (fictional Contoso text) | redact_pii_from_text, approved once | Organization, date, two persons, phone and email found; redacted text returned |
| text-agent.py (lab's Microsoft text) | redact_pii_from_text, approved in code | Microsoft, April 4 1975, Bill Gates, Paul Allen, phone and email found; redacted text returned |

## Design decisions

**Per-call approval instead of auto-approve.** The lab sets the tool to "Always auto-approve all tools". It was left on approval, the playground was approved once, and the client approves only calls whose server label is the Language tool.

**No Azure changes during the fix.** The connection, agent version and role assignments are as created on 19 December.

## Testing and evidence

| Check | Observed result |
|---|---|
| Direct MCP probe, 2025-11-15-preview | HTTP 200, 11 tools listed |
| Direct MCP probe, 2026-04-03-preview and 2025-11-07-preview | 404 (only 2025-11-15-preview exists for Language) |
| Direct redact_pii_from_text call | HTTP 200, entities and masked text |
| Agent run (client) | Approval request, then tool call with no error and correct answer |
| Agent run (playground) | Same, after "Approve once" |

## Known limitations

- The cause of the 19 December 400 errors was not proven. Nothing in the agent or connection changed. The likely causes are a service-side issue or delayed role propagation after the project identity was granted access that day.
- Tested on two short fictional passages only.

## What I learned

`tool_user_error` means the MCP server was reached and rejected the call. So check the tool endpoint directly before changing the agent. Testing api-versions ruled out a stale version: unlike the Speech MCP, Language has only one. MCP tools default to requiring approval, which surfaces as `mcp_approval_request` items that a client must answer with `previous_response_id`.

## Next steps

- Apply the same pattern to triaging carrier and customer emails.

## Security and responsible AI

Entra ID throughout; no keys. Tool calls require explicit approval. Only public facts and fictional sample text were sent for PII analysis.

## Attribution

Based on Microsoft Learning's [Develop a text analysis agent](https://microsoftlearning.github.io/mslearn-ai-language/Instructions/Exercises/02-language-agent.html) and its starter code. The initial run and the diagnosis used AI assistance.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
