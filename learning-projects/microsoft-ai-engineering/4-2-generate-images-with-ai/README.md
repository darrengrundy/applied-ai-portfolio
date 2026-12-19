# Image Generation Client (AI-103 Lab 4.2)

> Generate images from natural-language prompts with a gpt-image-2 deployment, Entra authentication and the OpenAI Python SDK.

## Project status

**Status:** Complete - live image generation validated in own subscription

**Context:** Microsoft AI-103 exercise 4.2; shared evidence with [DAX #7](../../ai-engineering-bootcamp/07-generate-images-with-ai/)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

An application needs to turn plain-language descriptions into images without storing API keys, and save the results for later use.

## Solution

Deployed gpt-image-2 in the existing Foundry resource and ran the lab's Python command-line client from VS Code. The client signs in with Microsoft Entra ID, sends each prompt to the image generation endpoint, decodes the base64 response and saves a numbered PNG.

## Architecture

Python console client -> OpenAI SDK pointed at the Azure OpenAI v1 endpoint -> gpt-image-2 deployment -> base64 PNG response -> local images folder.

Authentication uses `DefaultAzureCredential` with a bearer-token provider for the Cognitive Services scope, backed by the Azure CLI sign-in.

## Technologies

- Microsoft Foundry resource in East US 2
- gpt-image-2 (version 2026-04-21), Global Standard deployment
- Python, OpenAI Python SDK, Azure Identity and python-dotenv
- VS Code integrated terminal

## Key capabilities

- Interactive prompt loop with a quit command
- Text-to-image generation through `client.images.generate`
- Base64 decoding and numbered PNG output
- Keyless Entra authentication

## Repository structure

This page records the completed run. The client remains in the local lab workspace. Environment configuration and generated images from this run are not redistributed; DAX #7 carries the published example images.

## Setup

Requires a Foundry resource with a gpt-image-2 deployment and an Azure CLI sign-in to the correct tenant. Local settings are ENDPOINT (the resource's `/openai/v1/` endpoint) and MODEL_DEPLOYMENT.

Run `python image-client.py` from the lab folder, enter prompts, and type quit to finish.

## Demonstration

The learner ran four prompts in the VS Code terminal:

1. A robot eating spaghetti
2. Show the robot in a restaurant
3. A robot chef cooking pizza in a busy kitchen, cartoon style
4. A watercolour painting of Sydney Harbour at sunset with a robot on the Opera House steps

Each prompt produced a PNG of roughly 2.2-2.8 MB.

## Design decisions

Reused the existing Foundry resource and added a new gpt-image-2 deployment rather than creating a separate image resource. The August DAX #7 resource had since been deleted, so its configuration could not be reused.

## Testing and evidence

| Check | Observed result |
|---|---|
| Azure CLI sign-in | Correct tenant confirmed before running |
| Deployment | gpt-image-2 deployment in Succeeded state with image generation and image edit capabilities |
| Early calls | DeploymentNotFound for roughly 20 minutes after the deployment was created |
| Spaghetti and restaurant prompts | Both images saved after the deployment became available |
| Learner run | Four prompts completed and saved as image_1.png to image_4.png; session ended with quit |

## Known limitations

- Each request is independent, so a follow-up prompt such as "Show the robot in a restaurant" creates a new robot rather than editing the earlier image.
- Generated images were reviewed visually only; no automated quality or safety evaluation was run.
- The planned safety-signage adaptation remains unbuilt.

## What I learned

The OpenAI SDK works against Azure by pointing its base URL at the resource's `/openai/v1/` endpoint and passing an Entra token provider instead of a key. The model argument is the deployment name. A newly created deployment can report Succeeded and still return DeploymentNotFound for a period, so a waiting period is part of troubleshooting before changing code or configuration.

## Next steps

- Continue with lab 4.3 Generate videos with Microsoft Foundry, checking video generation cost first.
- Build the safety-signage adaptation with transport-specific prompts.

## Security and responsible AI

Used Entra authentication; no API keys were created or stored. Endpoints and environment files are excluded from this repository. Prompts were limited to course examples and original concept images. Default content filtering applied to the deployment.

## Attribution

Based on Microsoft Learning's [Generate images with AI](https://microsoftlearning.github.io/mslearn-ai-vision/Instructions/Exercises/02-generate-image.html) and the [mslearn-ai-vision lab files](https://github.com/MicrosoftLearning/mslearn-ai-vision). Environment checks and troubleshooting used AI assistance; the learner ran the interactive prompts.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
