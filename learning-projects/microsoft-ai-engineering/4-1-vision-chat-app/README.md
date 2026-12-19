# Vision-Enabled Chat App (AI-103 Lab 4.1)

> Ask a vision-capable model about fruit images from URLs and a local file, and get identification and recipe ideas.

## Project status

**Status:** Complete (core) - SDK exercise validated live; portal image upload not repeated

**Context:** Microsoft AI-103 exercise 4.1 (lab guide episode 22)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

Applications need to answer questions about images supplied either as public links or as local files.

## Solution

Ran the lab's Python chat client against the existing gpt-4.1 deployment through the Responses API. Prompts combined text with an image URL or a Base64-encoded local image.

## Architecture

Python client -> OpenAI SDK on the Azure OpenAI v1 endpoint -> gpt-4.1 deployment, with `input_text` and `input_image` content parts.

## Technologies

- Existing gpt-4.1 deployment (vision-capable)
- Python 3.13, OpenAI Python SDK (Responses API), Azure Identity bearer-token provider

## Key capabilities

- Image input by public URL
- Image input by Base64 data URL from a local file
- Combined developer instructions, text and image in one request

## Repository structure

This page records the completed run. Client code and results remain in the local lab workspace. Course sample images are not redistributed.

## Setup

Requires a vision-capable chat deployment and an Azure CLI sign-in. The client uses the resource's `/openai/v1/` endpoint, not the project endpoint.

## Demonstration

Three requests completed: a mango image with a dessert prompt, an orange image with a recipe prompt, and a local sample image correctly identified as dragon fruit, each with relevant suggestions.

## Design decisions

Reused the existing gpt-4.1 deployment instead of deploying gpt-5.2. The mango prompt was tested through the SDK rather than a separate portal image upload.

## Testing and evidence

| Check | Observed result |
|---|---|
| URL image (mango) | Identified mango; dessert ideas returned |
| URL image (orange) | Identified orange; recipes returned |
| Local Base64 image | Identified dragon fruit; recipes returned |
| Status | All three Responses API calls completed |

## Known limitations

- The client sends single requests and keeps no conversation history.
- Image identification is a model answer, not a guaranteed classification.
- The load-photo damage check adaptation remains unbuilt.

## What I learned

A vision request is a list of content parts. Local files are sent as Base64 data URLs with the correct MIME type; Base64 is an encoding, not encryption.

## Next steps

- Check synthetic load photos for damage and unsafe restraint.

## Security and responsible AI

Only Microsoft sample images were used; no personal photos or camera. Entra authentication; no keys stored.

## Attribution

Based on Microsoft Learning's [Develop a vision-enabled chat app](https://microsoftlearning.github.io/mslearn-ai-vision/Instructions/Exercises/01-gen-ai-vision.html) and its sample images. Code completion and the run used AI assistance under the learner's direction.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
