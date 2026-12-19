# Generative AI Speech (AI-103 Lab 3.3)

> Generate speech from text and transcribe audio with gpt-4o-mini-tts and gpt-4o-mini-transcribe deployments.

## Project status

**Status:** Complete - both applications validated live

**Context:** Microsoft AI-103 exercise 3.3 (lab guide episode 17)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

Applications increasingly need spoken output and transcription. Generative audio models offer both through the same SDK used for chat.

## Solution

Deployed gpt-4o-mini-tts and gpt-4o-mini-transcribe in the existing Foundry resource and ran the lab's two Python apps in VS Code: one generates an MP3 from text, the other transcribes a supplied WAV file.

## Architecture

Python apps -> AzureOpenAI client on the resource endpoint -> text-to-speech deployment (audio out) and transcription deployment (text out).

## Technologies

- gpt-4o-mini-tts and gpt-4o-mini-transcribe (version 2025-12-15), Global Standard, East US 2
- Python 3.13, OpenAI Python SDK, Azure Identity bearer-token provider

## Key capabilities

- Streaming text-to-speech saved to file
- File-based speech transcription returning plain text
- Keyless Entra authentication

## Repository structure

This page records the completed run. Code and audio remain in the local lab workspace; generated audio is not published.

## Setup

Requires the two speech model deployments and an Azure CLI sign-in. The client uses the resource endpoint and the deployment names as the model argument.

## Demonstration

Text-to-speech generated a 44,928-byte MP3 from "My voice is my passport!" with the alloy voice. Transcription of the supplied sample returned "Oh, man. On the other side of the screen, it all looks so easy."

## Design decisions

Created the deployments with the Azure CLI because the portal catalog search did not return the model. Reused the existing resource.

## Testing and evidence

| Check | Observed result |
|---|---|
| Deployments | Both speech deployments created and available |
| Speech generation | 44,928-byte MP3 produced and played |
| Transcription | Sample audio transcribed accurately |

## Known limitations

- File-based processing only; no live microphone or real-time session in this lab.
- Generated speech is AI-generated and should be disclosed as such.
- The driver voice-note adaptation remains unbuilt.

## What I learned

The deployment name is passed as the model. `audio.speech.with_streaming_response.create` writes generated audio to a file, and `audio.transcriptions.create` with `response_format="text"` returns a transcript.

## Next steps

- Summarize transcribed driver voice notes into incident reports.

## Security and responsible AI

Entra authentication; no keys stored. Only sample audio was transcribed. Generated audio is labelled as AI-generated and not redistributed.

## Attribution

Based on Microsoft Learning's [Use speech-capable generative AI models](https://microsoftlearning.github.io/mslearn-ai-language/Instructions/Exercises/03-gen-ai-speech.html) and its sample audio. Code completion and the run used AI assistance under the learner's direction.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
