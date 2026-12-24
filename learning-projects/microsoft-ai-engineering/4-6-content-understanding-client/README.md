# Content Understanding Client Application (AI-103 Lab 4.6)

> Create a business card analyzer from a JSON schema with the Content Understanding Python SDK, then call it from a client app.

## Project status

**Status:** Complete

**Context:** Microsoft AI-103 exercise 4.6 (lab guide episode 25)

**Lab run:** 24 December 2026, own Azure subscription

## Problem

Clicking an analyzer together in a Studio doesn't scale or version well. The lab shows how to define the analyzer as code, publish it, and consume it from an application.

## Solution

Filled in `biz-card.json` (base `prebuilt-document`, five `extract` fields: Company, Name, Title, Email, Phone) with the resource's default model identifiers. Completed `create-analyzer.py` to publish it as `businesscardanalyzer`, and `read-card.py` to send card images and print the fields.

## Architecture

biz-card.json -> `begin_create_analyzer` (long-running, `allow_replace=True`) -> analyzer on the Foundry resource. Card image bytes -> `begin_analyze_binary` -> typed fields + results.json.

## Technologies

- Azure Content Understanding on the existing East US 2 Foundry resource
- Model identifiers gpt-4.1 (completion) and text-embedding-3-large (embedding), mapped to existing deployments
- Python, azure-ai-contentunderstanding 1.1.0, azure-identity

## Key capabilities

- Analyzer defined and versioned as JSON
- Idempotent re-creation with `allow_replace`
- Binary upload analysis with SDK-managed polling
- Keyless Entra authentication

## Repository structure

This page records the completed run. Code remains in the local lab workspace; sample cards and results JSON are not published.

## Setup

Requires a Foundry resource connected to Content Understanding and an Azure CLI sign-in. Local settings are ENDPOINT (resource endpoint) and ANALYZER_NAME. Run `python create-analyzer.py`, then `python read-card.py biz-card-1.png`.

## Demonstration

| Card | Company | Name | Title |
|---|---|---|---|
| biz-card-1.png | Adventure Works Cycles | Roberto Tamburello | Engineering Manager |
| biz-card-2.png | Contoso Ltd. | Marie Duartes | Customer Advisor |

Email and phone were also returned correctly for both fictional cards.

## Design decisions

**Entra instead of keys.** The lab uses `AzureKeyCredential`; both scripts were changed to `DefaultAzureCredential` and the key setting removed, matching the rest of this portfolio.

**Model identifiers, not deployment names.** The schema references the model names in Content Understanding's default mappings, which the service maps to the resource's deployments.

## Testing and evidence

| Check | Observed result |
|---|---|
| create-analyzer.py | "Analyzer 'businesscardanalyzer' created successfully", status Succeeded |
| read-card.py, card 1 | All five fields correct |
| read-card.py, card 2 | All five fields correct |

All three runs succeeded on the first attempt.

## Known limitations

- Two sample cards only; no accuracy testing on real or messy cards.

## What I learned

Studio analyzers (lab 4.5) and SDK analyzers are the same resource object; code just makes them repeatable. `extract` fields return text that is actually in the document, while `generate` fields let the model write new text.

## Next steps

- Lab 4.7: Document Intelligence prebuilt and custom models.

## Security and responsible AI

No keys stored or printed. Only the lab's fictional business cards were analysed.

## Attribution

Based on Microsoft Learning's [Develop a Content Understanding client application](https://microsoftlearning.github.io/mslearn-ai-information-extraction/Instructions/Exercises/02-content-understanding-api.html) and its starter code and sample images. Code completion used AI assistance.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
