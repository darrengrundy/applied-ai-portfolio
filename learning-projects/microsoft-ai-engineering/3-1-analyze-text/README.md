# Hotel Review Text Analysis (AI-103 Lab 3.1)

> Detect language, extract named entities and redact personal information from hotel reviews with Azure Language.

## Project status

**Status:** Complete - all three SDK tasks validated live

**Context:** Microsoft AI-103 exercise 3.1 (lab guide episode 15)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

Free-text reviews arrive in several languages and can contain personal details. They need language detection, structured entities and safe redaction before further use.

## Solution

Ran the lab's Python client against the existing Foundry resource's Azure Language capability. Each of the five sample reviews was processed for language detection, named entity recognition and PII recognition with redacted text.

## Architecture

Python console client -> Azure Language text analytics APIs on the existing Foundry resource -> per-review results printed to the console.

## Technologies

- Azure Language in Foundry Tools (text analytics)
- Python 3.13, Azure AI Text Analytics SDK, Azure Identity (`DefaultAzureCredential`)

## Key capabilities

- Language detection with confidence scores
- Named entity recognition across locations, people, addresses, dates and products
- PII recognition with redacted output

## Repository structure

This page records the completed run. The client and output remain in the local lab workspace. The course sample reviews are not redistributed.

## Setup

Requires a Foundry or Azure AI Services resource and an Azure CLI sign-in. The local FOUNDRY_ENDPOINT setting is the resource endpoint, not the project endpoint.

## Demonstration

Four reviews were detected as English and one as French, each with confidence 1.00. Entity recognition identified landmarks, addresses and dates. PII recognition masked the sample email address and person name in the redacted text.

## Design decisions

Reused the existing Foundry resource; no new resource or project was required. Authentication used Entra ID rather than a key.

## Testing and evidence

| Check | Observed result |
|---|---|
| Language detection | 4 English, 1 French, confidence 1.00 |
| Named entities | Locations, addresses, dates and products returned per review |
| PII redaction | Sample email and person name masked |
| Completion | Run completed across all five reviews |

## Known limitations

- Default PII redaction was broad: some dates and person-type words such as "staff" were also masked. Categories need tuning for real use.
- Only course sample reviews were tested.
- The delivery-feedback adaptation remains unbuilt.

## What I learned

Language task APIs return structured results without a generative model. `recognize_pii_entities` adds redacted text, but its defaults need checking against application requirements.

## Next steps

- Apply sentiment and entity extraction to synthetic delivery feedback.
- Restrict PII categories to those the use case needs.

## Security and responsible AI

Entra authentication; no keys stored. Sample data contained fictitious personal details, which the run redacted. Endpoints and environment files are excluded.

## Attribution

Based on Microsoft Learning's [Analyze text](https://microsoftlearning.github.io/mslearn-ai-language/Instructions/Exercises/01-analyze-text.html) and its sample review files. Code completion and the run used AI assistance under the learner's direction.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
