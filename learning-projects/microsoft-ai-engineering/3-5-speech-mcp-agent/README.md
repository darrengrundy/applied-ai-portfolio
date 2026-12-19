# Speech MCP Agent (AI-103 Lab 3.5)

> A Foundry agent that calls Azure Speech through MCP to transcribe audio and synthesize speech, driven from a Python client.

## Project status

**Status:** Complete - core agent and client exercise validated live

**Context:** Microsoft AI-103 exercise 3.5 (lab guide episode 19)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

An agent needs speech skills without custom audio code, and every tool call should stay under the application's control.

## Solution

Created a speech agent on gpt-4.1 with an Azure Speech MCP connection authenticated by the project's managed identity, allowing only the text-to-speech and speech-to-text tools. A Python client calls the saved agent through the Responses API and approves each MCP call.

## Architecture

Python client -> Foundry speech agent -> Azure Speech MCP server -> private storage container for audio input and output.

## Technologies

- Foundry prompt agent on the existing gpt-4.1 deployment
- Azure Speech MCP tools (`speech_to_text`, `text_to_speech`)
- Private Standard LRS storage container with a time-limited SAS
- Python 3.13, Azure AI Projects SDK, Azure Identity

## Key capabilities

- Agent-driven transcription and synthesis through MCP
- Per-call approval for the two allowed tools
- Managed-identity connection from agent to tool

## Repository structure

This page records the completed run. Client code and results remain in the local lab workspace. The agent definition is not published because it carried a temporary storage access header.

## Setup

Requires a Foundry project, a chat deployment, a Speech MCP connection and a private storage container with an approved SAS that includes delete permission.

## Demonstration

Transcription of the public sample returned "Brevity is the soul of wit." Synthesis of "Better a witty fool, than a foolish wit!" with en-GB-SoniaNeural produced a 2.975-second MP3.

## Design decisions

The lab's API version 2025-11-15-preview was rejected by the service, which advertised 2026-04-03-preview; the client uses that. The sample SAS omitted delete permission, which the service requires for cleanup, so delete was added with the original two-hour expiry kept. Broad auto-approval was not enabled.

## Testing and evidence

| Check | Observed result |
|---|---|
| Transcription via agent | Sample audio transcribed correctly |
| Synthesis via agent | MP3 generated and played |
| Permission error | Resolved by adding the approved delete permission |
| Transient 424 error | Resolved on a single retry |

## Known limitations

- The portal-only greeting and synthesis prompts were not repeated; the lab prompts ran from the VS Code client.
- Synthesis cannot be rerun after the SAS expires without a new approved access method.
- The hands-free driver delay-logging adaptation remains unbuilt.

## What I learned

The client's identity and the MCP connection's managed identity are separate; each needs its own authorization. Lab instructions can lag live service API versions, so the service's advertised versions are the source of truth.

## Next steps

- Replace the SAS with a managed-identity storage path if the service supports it.

## Security and responsible AI

Storage is private and access was time-limited with learner approval. Temporary credentials and the raw agent definition are excluded from this repository. Only public sample audio was used.

## Attribution

Based on Microsoft Learning's [Use Azure Speech in an agent](https://microsoftlearning.github.io/mslearn-ai-language/Instructions/Exercises/05-azure-speech-mcp.html). Setup and client development used AI assistance under the learner's direction.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
