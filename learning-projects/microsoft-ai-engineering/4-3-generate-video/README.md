# Video Generation Client (AI-103 Lab 4.3)

> Generate short videos from a text prompt and from a reference image, using a fal video model hosted in Microsoft Foundry after Sora 2 was retired.

## Project status

**Status:** Complete (adapted) - Sora 2 retired; fal MiniMax H3 Max Turbo substituted; remix not available

**Context:** Microsoft AI-103 exercise 4.3 (lab guide episode 23)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

The lab teaches text-to-video and image-to-video generation with Sora 2. By December 2026 Sora 2 could no longer be deployed, so the exercise needed a current video model that runs through the same Foundry resource and Entra sign-in.

## Solution

Deployed Fal MiniMax H3 Max Turbo from the Foundry model catalog and completed the lab in two parts. In the portal playground, generated a video from the lab's director prompt. In VS Code, wrote a new Python client (the lab's Sora-based `video-app.py` was left unchanged) that keeps the lab's generate, poll and download structure but calls the fal model's REST endpoint.

## Architecture

Python client -> Foundry resource's fal provider endpoint (`text-to-video` or `image-to-video`) -> queued job -> status polling -> result with a video link -> authenticated download to a local MP4.

## Technologies

- Fal MiniMax H3 Max Turbo (version 2026-11-02), Global Standard deployment in the existing East US 2 Foundry resource
- Python 3.13, requests, python-dotenv, Azure Identity bearer-token provider (Cognitive Services scope)

## Key capabilities

- Text-to-video and image-to-video generation
- Asynchronous job handling with polling every 15 seconds
- Reference image sent as a Base64 data URL
- Upfront validation of required settings
- Keyless Entra authentication for requests and downloads

## Repository structure

This page records the completed run. The client remains in the local lab workspace. Generated videos, raw API responses (which contain links to the resource) and environment configuration are not published.

## Setup

Requires a Foundry resource with a fal video model deployment and an Azure CLI sign-in. Deploying fal models requires granting the Fal.EnableDeploy consent and accepting fal's terms in the portal. Local settings are FAL_ENDPOINT (the resource's fal provider path for the model) and FAL_MODEL.

Run `python video-app-fal.py text` for text-to-video or `python video-app-fal.py image` for image-to-video.

## Demonstration

| Run | Input | Result |
|---|---|---|
| Portal playground (12:47 PM) | "A director giving a presentation in a modern conference room." | Video generated in the playground |
| Python text-to-video | "A peaceful mountain lake at sunrise with mist rising from the water", 5 s, 768P, 16:9 | 4.4 MB MP4 |
| Python image-to-video | Lab reference image plus "The scene comes to life with gentle movement and ambient lighting", 5 s, 768P | 8.7 MB MP4 |

Each Python job completed in about 17 seconds.

## Design decisions

**Sora 2 unavailable.** The 2025-10-06 build was retired on 15 July 2026. Deploying the 2025-12-08 build failed with `ServiceModelDeprecated`, stating the model was deprecated from 2 November 2026. No other Sora version was offered.

**Substitute model.** Fal MiniMax H3 Max Turbo was chosen because it is in the Foundry catalog, uses the same resource and Entra authentication, and cost about $0.04 per second of video at 768P, against $0.10 per second quoted for Sora 2.

**New client, original kept.** The fal model is not served through the OpenAI video API the lab uses, so a separate client replaced the OpenAI SDK calls with REST requests while keeping the lab's structure.

**Remix skipped.** Sora's remix operation has no equivalent for this model.

## Testing and evidence

| Check | Observed result |
|---|---|
| Sora 2 deployment | Refused with ServiceModelDeprecated; nothing created |
| Fal deployment | Created and available after consent and terms acceptance |
| Playground | Director prompt video generated |
| Submit | HTTP 200 returning a job ticket: request ID, IN_QUEUE status, queue position, status, response and cancel links |
| Polling | IN_QUEUE -> IN_PROGRESS -> COMPLETED in about 17 seconds |
| Result | Video link, MP4 content type, file name and size, expanded prompt and timings |
| Download | Video link requires the bearer token; an anonymous request returned 401 |
| Generation count | Two Python generations plus one playground video |

## Known limitations

- This is an adaptation: the model, API shape and parameters differ from the Sora 2 lab as written.
- The remix step was not completed.
- fal is a third-party provider: prompts and images are processed by fal outside Microsoft's own model hosting, so its terms and data handling apply.
- Output quality was reviewed visually only.
- The safety-induction clip adaptation remains unbuilt.

## What I learned

Video generation is asynchronous: the first call returns a job ticket, not a video, and the client polls a status link until the job completes before fetching the result. With `prompt_expansion_mode` set to balanced, fal rewrites a one-line prompt into a detailed shot description before generating; the rewritten prompt is returned in the result. When a lab's model is retired, the catalog's current models and the service's own errors are the source of truth.

## Next steps

- Continue with lab 4.4 Analyze images with Content Understanding.
- Produce a short synthetic safety-induction clip, keeping an eye on per-second cost.

## Security and responsible AI

Entra authentication for every request and download; no API keys. Video links sit behind the resource's authentication. Prompts were limited to lab examples with no real people. Data sent to the fal model is handled under fal's terms. Generated videos and raw responses are not redistributed.

## Attribution

Based on Microsoft Learning's [Generate video with Sora in Microsoft Foundry](https://microsoftlearning.github.io/mslearn-ai-vision/Instructions/Exercises/03-generate-video.html) and its reference image, adapted for a fal model. Client development used AI assistance; the learner approved the model substitution and costs.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
