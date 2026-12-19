# Voice Live Agent (AI-103 Lab 3.6)

> A real-time voice conversation with a Foundry agent using the Azure Speech Voice Live SDK.

## Project status

**Status:** Complete (core) - live conversation validated; interruption not tested

**Context:** Microsoft AI-103 exercise 3.6 (lab guide episode 20)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

Voice assistants need low-latency, turn-based conversation with streamed audio, not file uploads.

## Solution

Created a chat agent on gpt-4.1 with Voice mode enabled in the Foundry portal. Implemented the five missing Voice Live steps in the lab's Python client: connect, initialize audio, configure the session, start playback and process server events.

## Architecture

Python client (microphone in, speaker out) -> Voice Live persistent session -> Foundry chat agent on gpt-4.1.

## Technologies

- Azure Speech Voice Live (api-version 2026-01-01-preview), azure-ai-voicelive SDK
- Foundry prompt agent with Voice mode on the existing gpt-4.1 deployment
- Python 3.13, Azure Identity

## Key capabilities

- Persistent asynchronous voice session
- 24 kHz mono PCM16 audio in 50 ms chunks
- Semantic voice activity detection, echo cancellation and noise reduction
- Playback cleared when the user starts speaking, to support interruption

## Repository structure

This page records the completed run. Client code remains in the local lab workspace. No conversation audio or transcript is published.

## Setup

Requires a Foundry agent with Voice mode and an Azure CLI sign-in. Running the client opens the microphone and streams audio to Azure until timeout or stop; a headset avoids feedback.

## Demonstration

With the learner's approval for microphone streaming, the session configured, connected to the agent, captured a spoken question and played the agent's spoken answer about speech recognition. The session was then stopped.

## Design decisions

Reused the existing resource. The teaching session is capped at three minutes and shuts down microphone and playback streams on exit. The client does not save microphone audio.

## Testing and evidence

| Check | Observed result |
|---|---|
| Session setup | Session configured and speakers ready |
| Agent connection | Client connected to the voice-enabled agent |
| Live turn | Spoken question answered by the agent |
| Shutdown | Session stopped cleanly; microphone off |

## Known limitations

- Interruption and a second conversational turn were implemented but not separately verified.
- The portal voice session was configured but not started; the live test used the Python client.
- The real-time dispatch assistant adaptation remains unbuilt.

## What I learned

Voice Live is a persistent event-driven session, unlike file-based speech APIs or single tool calls. Server events carry recognized text, response text, audio chunks and speech start and stop signals.

## Next steps

- Verify interruption and multi-turn behaviour.
- Prototype a voice dispatch assistant.

## Security and responsible AI

Microphone streaming happened only with explicit learner approval. No raw audio was stored. Entra authentication; no keys stored.

## Attribution

Based on Microsoft Learning's [Develop a Voice Live agent](https://microsoftlearning.github.io/mslearn-ai-language/Instructions/Exercises/06-voice-live-agent.html). Code completion used AI assistance; the learner held the live conversation.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
