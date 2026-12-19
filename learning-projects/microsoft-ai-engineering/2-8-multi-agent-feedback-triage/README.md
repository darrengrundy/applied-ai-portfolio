# Multi-Agent Feedback Triage (AI-103 Lab 2.8)

> Three Agent Framework agents run in sequence to summarize customer feedback, classify it and recommend an action.

## Project status

**Status:** Complete - core SDK exercise validated live

**Context:** Microsoft AI-103 exercise 2.8 (lab guide episode 14)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

Customer feedback needs consistent handling: a short summary, a category and a next action. Splitting these into specialist agents keeps each instruction set focused.

## Solution

Built the lab's sequential orchestration with the Agent Framework `SequentialBuilder`. A summarizer, a classifier and an action agent share one model deployment and run in a fixed order, with outputs collected from all three.

## Architecture

Python console client -> `SequentialBuilder` workflow -> summarizer -> classifier -> action agent, all using the existing gpt-4.1 deployment through the Foundry project.

## Technologies

- Microsoft Agent Framework SDK, `SequentialBuilder` with `output_from="all"`
- Existing gpt-4.1 deployment in the shared Foundry project
- Python 3.13, Azure Identity

## Key capabilities

- Fixed-order multi-agent orchestration
- Specialist agents defined by instructions over a shared model
- Collected output from every participant

## Repository structure

This page records the completed run. The client code and run output remain in the local lab workspace. Environment configuration is not redistributed.

## Setup

Requires a Foundry project with a chat model deployment and an Azure CLI sign-in. An optional LAB_FEEDBACK setting overrides the sample feedback.

## Demonstration

Sample feedback asked for a dark mode for a dashboard used late at night. The summarizer captured the request, the classifier returned "Feature request", and the action agent recommended adding a dark mode option.

## Design decisions

Reused the existing project and gpt-4.1 deployment instead of creating a new project and gpt-5 deployment.

## Testing and evidence

| Check | Observed result |
|---|---|
| Live run | All three agents responded through the existing deployment |
| Order | Summarizer, classifier and action ran in sequence |
| Classification | Dark-mode feedback classified as Feature request |
| Completion | Run finished with all participant outputs collected |

## Known limitations

- One sample feedback item was tested.
- The optional A2A remote-agent extension (lab 2.9) was not run.
- The planned Chain of Responsibility adaptation remains unbuilt here; related work exists in the [CoR multi-agent prototype](../../../my-lane-projects/transport-cor-multi-agent/).

## What I learned

Sequential orchestration uses a fixed participant order, unlike concurrent execution or dynamic handoffs. Agents can specialize through instructions while sharing one deployment.

## Next steps

- Try concurrent and handoff orchestration patterns.
- Apply the pattern to transport exception triage.

## Security and responsible AI

Authentication uses Entra ID through the Azure CLI; no keys are stored. Only the lab's sample feedback was processed.

## Attribution

Based on Microsoft Learning's [Develop a multi-agent solution with Microsoft Agent Framework](https://microsoftlearning.github.io/mslearn-ai-agents/Instructions/Exercises/08-agent-framework-multi-agents.html). Code completion and the run used AI assistance under the learner's direction.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
