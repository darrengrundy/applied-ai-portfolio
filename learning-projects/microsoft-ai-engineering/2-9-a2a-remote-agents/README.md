# Remote Agents with the A2A Protocol (AI-103 Lab 2.9)

> Host two Foundry-backed agents as A2A servers with discoverable agent cards, then use a routing agent that discovers them and chains their work.

## Project status

**Status:** Complete

**Context:** Microsoft AI-103 exercise 2.9 (lab guide episode 14 extension)

**Lab run:** 26 December 2026, own Azure subscription

## Problem

Agents built by different teams or on different frameworks need a common way to find each other and exchange work. The lab uses the Agent-to-Agent (A2A) protocol so a routing agent can discover and call remote agents through a standard interface.

## Solution

Completed the lab's starter code:

- `agent_definitions.py`: a **TitleAgent** (Agent Framework `Agent` on a Foundry chat client), its `generate_blog_title` skill and its A2A agent card.
- `a2a_server.py`: Starlette routes that publish the card at `/.well-known/agent-card.json` and accept JSON-RPC messages.
- `agent_executor.py`: converts each A2A message into an agent run, streams the reply back as A2A artifacts, and marks the task complete.
- `routing_client.py`: resolves each remote agent's card, wraps it as an `A2AAgent` and exposes it to the routing agent as a tool.

The OutlineAgent comes with the starter code and shares the same server and executor.

## Architecture

User prompt -> routing agent (Foundry, gpt-5-mini) -> discovers agent cards -> A2A JSON-RPC calls to TitleAgent (port 10007) and/or OutlineAgent (port 10008) -> each runs on gpt-5-mini -> streamed artifacts -> routing agent's combined answer.

## Technologies

- Microsoft Agent Framework (agent-framework-foundry 1.16.1) with Microsoft Foundry
- A2A SDK 1.3.0 (JSON-RPC binding, protocol 1.0, streaming)
- Existing gpt-5-mini deployment; Azure CLI credential
- Python 3.13, Starlette

## Key capabilities

- Agent discovery through standard agent cards
- Remote agents used as tools by an orchestrating agent
- Streaming task updates and artifacts over A2A
- Multi-step chaining: the router feeds the title it gets back into the outline request

## Repository structure

This page records the run. Code remains in the local lab workspace.

## Setup

Requires a Foundry project with a chat model deployment and an Azure CLI sign-in. Settings are FOUNDRY_PROJECT_ENDPOINT and FOUNDRY_MODEL. Run `python run_all.py` to start both servers and the routing chat.

## Demonstration

| Prompt | Remote agent(s) called | Result |
|---|---|---|
| Title for a post about remote agents | TitleAgent | One catchy title |
| Outline for "Why agents need a common protocol" | OutlineAgent | 5 sections, 2 bullets each |
| Title and outline for an article about React (lab prompt) | TitleAgent, then OutlineAgent with that title | Title plus a 6-section outline |

The lab's own `run_all.py` gave the same pattern for the React prompt.

## Design decisions

**Existing project and model.** Skipped creating a project through the Foundry Toolkit, and used the existing gpt-5-mini deployment instead of deploying gpt-5.4, so no new deployment was needed.

**Scripted test driver.** A small driver sent the three prompts non-interactively and logged which remote agent each step called.

## Testing and evidence

| Check | Observed result |
|---|---|
| Agent cards | HTTP 200 for both, with name, skill, URL, JSON-RPC protocol 1.0 and streaming |
| Routing | Each prompt called the expected agent(s); the combined prompt chained title then outline |
| run_all.py | Both servers started, both agents were discovered, the lab prompt was answered, and the servers shut down cleanly |

All runs succeeded on the first attempt.

## Known limitations

- Runs on localhost only, without authentication on the A2A endpoints.
- The TitleAgent's raw reply arrives twice under the same artifact ID (streamed chunks, then the final response). The router de-duplicates it, so the user sees one title.

## What I learned

An agent card is the A2A contract: other agents read its description and skills to decide when to call it. The executor is the bridge between protocol and framework, and the routing agent treats remote agents just like local tools.

## Next steps

- Apply the pattern to split freight-document work across specialist agents.

## Security and responsible AI

Entra (Azure CLI) authentication to Foundry; no keys. The local A2A servers were stopped after testing. Only generic blog topics were used as prompts.

## Attribution

Based on Microsoft Learning's [Connect to remote agents with A2A protocol](https://microsoftlearning.github.io/mslearn-ai-agents/Instructions/Exercises/09-multi-remote-agents-with-a2a.html) and its starter code. Code completion and testing used AI assistance.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
