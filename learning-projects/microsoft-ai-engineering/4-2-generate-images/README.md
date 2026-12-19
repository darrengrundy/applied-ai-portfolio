# Image Generation Client (AI-103 Lab 4.2)

> Generate images from text prompts with a gpt-image-2 deployment in Microsoft Foundry and a small Python client that uses the OpenAI SDK.

## Project status

**Status:** Complete - model deployed and Python client generated four images

**Context:** Microsoft AI-103 exercise 4.2; shared evidence with DAX #7

**Lab run:** 19 December 2026, own Azure subscription

## Problem

An application needs to turn a written description into an image, such as safety signage or a training illustration, without anyone opening a design tool.

## Solution

Deployed gpt-image-2 from the Foundry model catalog into the existing Foundry project with default settings. Configured the course image client with the resource's Azure OpenAI v1 endpoint and deployment name, then ran it from VS Code. Each prompt was sent to the model and the returned image was saved locally as a PNG.

## Architecture

Python console client -> OpenAI SDK (`images.generate`) -> Azure OpenAI v1 endpoint on the Foundry resource -> gpt-image-2 deployment. The client receives base64 image data (`b64_json`), decodes it and writes `images/image_<n>.png`.

## Technologies

- Microsoft Foundry, gpt-image-2 (version 2026-04-21), Global Standard deployment
- Python 3.13, OpenAI Python SDK, Azure Identity, python-dotenv
- Entra ID sign-in through `DefaultAzureCredential` and a bearer-token provider; no API key in the client

## Key capabilities

- Text-to-image generation from a console prompt loop
- Keyless authentication with the Azure CLI sign-in
- Base64 decoding and PNG save for each image

## Repository structure

This page records the completed run. The client code and generated images stay in the local lab workspace. Environment configuration is not redistributed.

## Setup

Requires the existing Foundry project and a gpt-image-2 deployment. Local settings are ENDPOINT (the resource's `/openai/v1/` Azure OpenAI endpoint, not the project endpoint) and MODEL_DEPLOYMENT. Sign in with `az login` for the intended tenant, then run `python image-client.py` from the local lab folder. Type `quit` to finish.

## Demonstration

Four prompts were run from the VS Code terminal, each saving an image:

1. A robot eating spaghetti
2. Show the robot in a restaurant
3. A robot chef cooking pizza in a busy kitchen, cartoon style
4. A watercolour painting of Sydney Harbour at sunset with a robot on the Opera House steps

## Design decisions

Reused the existing Foundry project and resource rather than creating a new one. Kept the deployment's default Global Standard settings, which bill per image and need no cleanup between labs. The course client was reused unchanged apart from its configuration.

## Testing and evidence

| Check | Observed result |
|---|---|
| Deployment | gpt-image-2 deployment showed Succeeded in the portal |
| Early calls | Playground and client both returned DeploymentNotFound for about 20 minutes after deployment |
| Python client | Four prompts returned images saved as image_1.png to image_4.png (about 2.2-2.8 MB each) |
| Stateless calls | "Show the robot in a restaurant" produced a new robot, not the spaghetti robot |
| Playground | Not separately evidenced; it was tested only during the propagation delay |

## Known limitations

- The client keeps no conversation history, so follow-up prompts can't refine an earlier image.
- Image quality and content safety depend on the model and its content filters.
- The planned supply-chain adaptation (safety signage and training illustrations) remains unbuilt.

## What I learned

A new deployment can report Succeeded and still return DeploymentNotFound for up to about 20 minutes. This is a propagation delay, not a code or configuration error. The image API is stateless: each `images.generate` call stands alone, so refinement needs the earlier image or prompt context to be sent again. The client must use the resource's Azure OpenAI v1 endpoint, not the Foundry project endpoint.

## Next steps

- Log lab 4.1 (vision-enabled chat app), which was run before this lab.
- Continue with lab 4.3 video generation, checking its cost first.

## Security and responsible AI

Used Entra authentication; keys and real endpoints are excluded from this repository. Prompts were benign course examples. Generated images are AI-created and are labelled as such wherever they are shown.

## Attribution

Based on Microsoft Learning's [Generate images with AI](https://microsoftlearning.github.io/mslearn-ai-vision/Instructions/Exercises/02-generate-image.html) and its [image client lab files](https://github.com/MicrosoftLearning/mslearn-ai-vision). Setup used AI assistance; the learner ran the interactive Python demonstration.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
