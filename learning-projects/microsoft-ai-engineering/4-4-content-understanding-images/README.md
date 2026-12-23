# Image Analysis with Content Understanding (AI-103 Lab 4.4)

> Build a custom Azure Content Understanding analyzer that returns a description and a list of tags for any image, then call it from a Python client.

## Project status

**Status:** Complete

**Context:** Microsoft AI-103 exercise 4.4 (lab guide episode 24)

**Lab run:** 24 December 2026, own Azure subscription

## Problem

Free-form image captions are hard to store, search or compare. The lab shows how to get the same structured fields back from every image, defined once as a schema, instead of writing a new prompt for each picture.

## Solution

In Content Understanding Studio, connected the existing Foundry resource, created an image analysis project from the Image Analysis template (start from scratch), and defined two generated fields: **Description** (string) and **Tags** (list of strings). Tested the schema on the lab's lion photo, then built it as the analyzer `animal_image_analyzer`. In VS Code, completed the lab's `analyze-image.py` to send local images to that analyzer and print the typed fields.

## Architecture

Python client -> Content Understanding endpoint on the Foundry resource -> custom analyzer (Image Analysis base + two-field schema, gpt-4.1 for generation) -> long-running analysis -> typed result fields.

## Technologies

- Azure Content Understanding (API version 2025-11-01, GA) in the existing East US 2 Foundry resource
- Existing gpt-4.1 and gpt-5-mini deployments as the analyzer's completion models; text-embedding-3-large deployed automatically when the resource was connected
- Existing storage account in the lab resource group (new blob container for the Studio project)
- Python 3.13, azure-ai-contentunderstanding 1.1.0, Azure Identity

## Key capabilities

- Custom schema with generated fields, defined without code
- One analyzer reused for any image
- Typed output: `value_string` for the description, `value_array` of strings for the tags
- Long-running operation handled by the SDK poller
- Keyless Entra authentication

## Repository structure

This page records the completed run. The client remains in the local lab workspace. Sample images, analysis JSON and environment configuration are not published.

## Setup

Requires a Foundry resource connected to Content Understanding (which sets default completion and embedding deployments), a storage account for the Studio project, and an Azure CLI sign-in. Local settings are ENDPOINT (the resource's Foundry services root, not the project or OpenAI endpoint) and ANALYZER.

Run `python analyze-image.py` and enter 1, 2 or 3 to pick a sample image.

## Demonstration

| Run | Image | Description (summary) | Tags |
|---|---|---|---|
| Studio test | lion.jpg | Male lion sitting in tall savanna grass, looking at the camera, scattered trees behind | 9, starting lion, savanna, grassland |
| Python image 1 | Giraffe | Giraffe in a grassy savanna under a partly cloudy sky | giraffe, savanna, wildlife, grassland, clouds, nature, animal, Africa |
| Python image 2 | Elephant | Elephant facing the camera in tall grass, ears spread, tusks visible | elephant, savanna, wildlife, nature, grassland, animal, tusks |
| Python image 3 | Lion | Male lion in tall dry grass looking to the side, partly camouflaged, low-angle light | lion, male lion, savanna, grassland, wildlife, nature, animal, big cat |

## Design decisions

**Reused existing resources.** The analyzer runs on the Foundry resource and model deployments already used for earlier labs, and the Studio project stores files in an existing storage account, so no new paid models were deployed.

**Field types matter.** Tags were defined as a list of strings rather than a single string, so the client receives a real list it could index or filter on.

## Testing and evidence

| Check | Observed result |
|---|---|
| Resource connection | Default deployments set; embedding model auto-deployed |
| Studio analysis on lion.jpg | Description and 9 tags returned |
| Build analyzer | "Built successfully"; analyzer listed on the resource |
| Python client | All three sample images analyzed on the first attempt, each returning Description and Tags |

## Known limitations

- Output quality was reviewed visually against the three sample images only.
- Generated fields can vary between runs; no confidence or grounding checks were applied.
- The proof-of-delivery photo adaptation remains unbuilt.

## What I learned

Content Understanding turns a generative model into a repeatable extractor: the schema, not a prompt, decides what comes back, and each field arrives typed. `begin_analyze` is a long-running operation like video generation (submit, poll, result), but the SDK's poller does the waiting. The analyzer is a resource-level object, so it exists only once Build analyzer is pressed; running an analysis in the Studio does not create it.

## Next steps

- Continue with labs 4.5 to 4.7 (lab guide episode 25).
- Try the same schema approach on proof-of-delivery photos.

## Security and responsible AI

Entra authentication throughout; no keys. Only the lab's sample wildlife images were analyzed. Endpoints, resource names beyond the lab project and raw results are not published.

## Attribution

Based on Microsoft Learning's [Analyze images with Azure Content Understanding](https://microsoftlearning.github.io/mslearn-ai-vision/Instructions/Exercises/04-content-understanding.html) and its sample images and starter code. Completion of the starter code used AI assistance.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
