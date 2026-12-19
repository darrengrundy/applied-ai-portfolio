# Text and Speech Translation (AI-103 Lab 3.7)

> Translate text with Azure Translator and translate a spoken phrase into French, Spanish and Hindi speech.

## Project status

**Status:** Complete (core) - text and speech clients validated live; portal playground not exercised

**Context:** Microsoft AI-103 exercise 3.7 (lab guide episode 21); shared evidence with [DAX #8](../../ai-engineering-bootcamp/08-translate-text-and-speech/)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

A multilingual workforce needs messages translated in text and in speech, with source language detected automatically.

## Solution

Ran the lab's two Python clients in VS Code. The text client lists supported languages and translates sample sentences with automatic source detection. The speech client recognizes one spoken phrase, translates it into three languages and speaks each translation with a matching neural voice.

## Architecture

Text client -> Azure Translator text API. Speech client -> microphone -> Speech translation recognizer -> separate speech synthesizer per target language.

## Technologies

- Azure Translator in Foundry Tools (azure-ai-translation-text)
- Azure Speech translation and neural voices (French, Spanish, Hindi)
- Python 3.13, Azure Identity

## Key capabilities

- Supported-language lookup
- Automatic source-language detection
- Speech-to-speech translation into multiple targets

## Repository structure

This page records the completed run. Client code and text results remain in the local lab workspace. Microphone-derived audio is not published.

## Setup

Requires a Foundry or AI Services resource with Translator and Speech and an Azure CLI sign-in. The speech client needs a microphone.

## Demonstration

The text client returned 156 supported languages, translated "Hello world!" to French and Spanish, and detected French in "C'est un test", translating it to "It's a test". With the learner's approval, the speech client recognized one phrase and played French, Spanish and Hindi translations.

## Design decisions

Reused the existing resource with no new resources, deployments or keys.

## Testing and evidence

| Check | Observed result |
|---|---|
| Supported languages | 156 returned |
| Text translation | Three sample translations correct, sources detected |
| Speech translation | One utterance translated and spoken in three languages |
| Microphone | Recognition ended after one utterance; microphone off |

## Known limitations

- The optional portal Translator playground was not exercised.
- Single-utterance recognition only; continuous translation was not tested.
- The driver safety-briefing adaptation remains unbuilt.

## What I learned

Translation results are text; spoken output needs a separate synthesizer and a voice for each target language. Text translation can detect the source language automatically, while speech translation needs the recognition language set.

## Next steps

- Translate synthetic safety briefings for a multilingual driver workforce.

## Security and responsible AI

Microphone use was explicitly approved by the learner. The phrase and its audio are not published. Entra authentication; no keys stored.

## Attribution

Based on Microsoft Learning's [Translate text and speech](https://microsoftlearning.github.io/mslearn-ai-language/Instructions/Exercises/07-translation.html). Code completion used AI assistance; the learner provided the spoken input.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
