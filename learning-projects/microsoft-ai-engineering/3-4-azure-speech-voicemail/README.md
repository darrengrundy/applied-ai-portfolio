# Voicemail Speech App (AI-103 Lab 3.4)

> Synthesize a greeting and transcribe voicemail messages with the Azure Speech SDK.

## Project status

**Status:** Complete - synthesis and recognition validated live

**Context:** Microsoft AI-103 exercise 3.4 (lab guide episode 18)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

A voicemail system needs a natural spoken greeting and reliable transcription of recorded messages.

## Solution

Ran the lab's Speech SDK app in VS Code. It synthesizes a greeting to a WAV file with a neural voice and recognizes each supplied voicemail recording.

## Architecture

Python app -> Azure Speech SDK (`SpeechSynthesizer`, `SpeechRecognizer`) -> existing Foundry resource's speech capability, authenticated with Entra ID.

## Technologies

- Azure Speech in Foundry Tools, en-US Serena DragonHD neural voice
- Python 3.13, Azure Speech SDK, Azure Identity

## Key capabilities

- Text-to-speech to a WAV file
- Single-utterance recognition from audio files
- Result-reason checks before accepting output

## Repository structure

This page records the completed run. Code, generated audio and transcripts remain in the local lab workspace and are not published.

## Setup

Requires a Foundry or AI Services resource with speech and an Azure CLI sign-in. Run with the demo option to synthesize the greeting and transcribe all messages.

## Demonstration

Synthesized a 4.75-second greeting (152,046-byte WAV) and recognized both supplied voicemail messages.

## Design decisions

Reused the existing resource with no new deployments. Replaced the sample's audio playback helper with the Windows built-in player after the original stalled on the generated WAV.

## Testing and evidence

| Check | Observed result |
|---|---|
| Synthesis | 4.75-second greeting generated |
| Recognition | Both voicemail messages transcribed |
| Completion | App reported completion in the VS Code debug console |

## Known limitations

- Recognition did not always preserve spacing and casing exactly.
- `recognize_once_async` handles one utterance; continuous recognition was not exercised.
- No microphone input was used.

## What I learned

The Speech SDK differs from the OpenAI audio APIs: `SpeechConfig` holds endpoint, authentication and voice, audio configs route input and output to files, and results must be checked by reason, with cancellation details inspected on failure.

## Next steps

- Build spoken delivery-status read-outs for warehouse staff.

## Security and responsible AI

Entra authentication; no keys stored. Only Microsoft sample recordings were processed.

## Attribution

Based on Microsoft Learning's [Recognize and synthesize speech](https://microsoftlearning.github.io/mslearn-ai-language/Instructions/Exercises/04-azure-speech.html) and its sample audio. Code completion and the run used AI assistance under the learner's direction.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
