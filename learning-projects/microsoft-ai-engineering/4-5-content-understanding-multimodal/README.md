# Multimodal Analysis with Content Understanding (AI-103 Lab 4.5)

> Build four Azure Content Understanding analyzers in the Studio, one each for invoices, slide images, voicemail audio and meeting video, and test each on a second sample.

## Project status

**Status:** Complete

**Context:** Microsoft AI-103 exercise 4.5 (lab guide episode 25)

**Lab run:** 24 December 2026, own Azure subscription

## Problem

Business information arrives as PDFs, images, recordings and video. Each format usually needs its own tool, and the output comes back in a different shape every time. The lab shows one service returning the same kind of typed fields for all four.

## Solution

Created four projects in Content Understanding Studio, each on the existing Foundry resource, and defined a schema for each:

- **invoiceanalyzer** (Invoice template, schema from Suggest, plus TotalQuantity). Trained on invoice-1234, tested on invoice-1235.
- **slideanalyzer** (Image Analysis): Title, Summary, Charts (integer), QuarterlyRevenue (list of objects: Quarter, Revenue) and ProductCategories (list of objects: ProductCategory, RevenuePercentage). Built on slide-1, tested on slide-2.
- **voicemailanalyzer** (Audio Analysis): Caller, Summary, Actions, CallbackNumber and AlternativeContacts (list of strings). Built on call-1, tested on call-2.
- **meetinganalyzer** (Video Analysis): Summary, Participants (integer), ParticipantNames and SharedSlides (lists of strings), and AssignedActions (list of objects: Task, AssignedTo). Built on meeting-1, tested on meeting-2.

## Architecture

Sample file -> Content Understanding Studio project (template base analyzer + custom field schema) -> gpt-4.1 completion and text-embedding-3-large via the resource's default deployments -> Build analyzer -> resource-level analyzer tested in the Studio's Test tab.

## Technologies

- Azure Content Understanding (API version 2025-11-01) on the existing East US 2 Foundry resource
- Existing gpt-4.1 and text-embedding-3-large deployments
- Existing storage account (Studio project container)

## Key capabilities

- Document, image, audio and video analyzers from one service
- Extracted fields (invoice values with confidence) and generated fields (summaries, actions)
- Nested schemas: lists of objects with typed subfields
- Transcription and speaker turns for audio and video

## Repository structure

This page records the completed run. Sample files, recordings and analysis JSON are course materials and are not redistributed.

## Setup

Requires a Foundry resource connected to Content Understanding (default completion and embedding deployments set) and a storage account for Studio projects. The lab's sample content is downloaded from the Microsoft Learning repository and uploaded in the Studio.

## Demonstration

| Analyzer | Build sample | Test sample result |
|---|---|---|
| invoiceanalyzer | invoice-1234: #1234, 3 line items, total $82.62, confidences 92-99% | invoice-1235: total $115.62, quantity 5 |
| slideanalyzer | slide-1: Adventure Works, 2 charts, quarterly revenue and product categories | slide-2: Contoso, 1 chart, quarterly revenue, no categories (as expected) |
| voicemailanalyzer | call-1: caller Ava, callback number and email | call-2: caller Davis, service-centre car pickup, callback number and address |
| meetinganalyzer | meeting-1: 3 participants, 1 slide, 2 assigned actions | meeting-2: 2 participants, 1 slide ("Projected user adoption"), 1 action |

## Design decisions

**Reused existing resources.** All four projects ran on the resource, model deployments and storage account from lab 4.4, so nothing new was deployed.

**Typed lists over strings.** Revenue by quarter, product categories and meeting actions were modelled as lists of objects so a client receives structured rows rather than prose.

## Testing and evidence

| Check | Observed result |
|---|---|
| Four analyzers built | All listed on the resource with status Ready |
| Invoice extraction | Header fields, line items and totals returned with confidence scores |
| Slide generation | Swapped two category percentages on slide-1 (returned Accessories 40 / Clothing 35; chart shows the reverse) |
| Audio and video | Transcripts with speaker turns; summaries, names and actions correct against the recordings |
| Second-sample tests | All four passed in the Test tab |

## Known limitations

- The optional prebuilt Layout playground step in the Foundry portal was not run.
- Generated values can be wrong without warning, as the slide-1 percentage swap shows; there is no confidence score on generated fields.
- Each analyzer was tested on one extra sample only.

## What I learned

The same service handles four media types; only the base template changes. Extracted fields come back with confidence and grounding, while generated fields are the model's own wording and need checking. Video and audio analysis is a long-running job: transcription happens first, then field generation over the transcript and key frames.

## Next steps

- Lab 4.6: create and call an analyzer from code.

## Security and responsible AI

Entra sign-in throughout; no keys. Only the lab's fictional sample files were analysed. Recordings, transcripts, endpoints and raw results are not published.

## Attribution

Based on Microsoft Learning's [Create a multimodal analysis solution with Azure Content Understanding](https://microsoftlearning.github.io/mslearn-ai-information-extraction/Instructions/Exercises/01-content-understanding.html) and its sample content. The Studio was operated with AI assistance.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
