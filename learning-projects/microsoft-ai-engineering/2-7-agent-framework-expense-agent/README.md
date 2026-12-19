# Expense Claim Agent (AI-103 Lab 2.7)

> A Microsoft Agent Framework agent that turns expense data into an itemized claim and calls a custom Python tool to simulate submitting it.

## Project status

**Status:** Complete - core SDK exercise validated live

**Context:** Microsoft AI-103 exercise 2.7 (lab guide episode 13)

**Lab run:** 19 December 2026, own Azure subscription

## Problem

An assistant that prepares expense claims needs to read structured expense data, total it correctly and hand the result to an action, without the action having real side effects during development.

## Solution

Built the lab's Agent Framework client in Python. The agent receives the expense data and a user request, then calls a decorated `submit_claim` tool that prints a simulated email. No email is sent.

## Architecture

Python console client -> Agent Framework `Agent` -> `FoundryChatClient` -> existing gpt-4.1 deployment in the Foundry project. Tool calls requested by the model run locally in Python and their results return to the model.

## Technologies

- Microsoft Agent Framework SDK (`Agent`, `@tool`, `FoundryChatClient`)
- Existing gpt-4.1 deployment in the shared Foundry project
- Python 3.13, Azure Identity (`AzureCliCredential`), python-dotenv, pydantic field descriptions

## Key capabilities

- Custom function tool with typed, described arguments
- Model-driven tool invocation with the result returned to the agent
- Itemized claim with a computed total
- Explicit confirmation that the email was simulated

## Repository structure

This page records the completed run. The client code remains in the local lab workspace. Environment configuration and course data files are not redistributed.

## Setup

Requires a Foundry project with a chat model deployment and an Azure CLI sign-in. Local settings are PROJECT_ENDPOINT and MODEL_DEPLOYMENT_NAME. Run the client and enter `Submit an expense claim` at the prompt.

## Demonstration

The agent produced an itemized claim for taxi 24.00, dinner 65.50 and hotel 125.90, totalling 215.40, invoked `submit_claim` and confirmed the email was simulated.

## Design decisions

Reused the existing Foundry project and gpt-4.1 deployment instead of creating a new project and deploying gpt-5 from VS Code. The tool's approval mode is set to never require approval because it only prints; a tool with real effects would need an approval step.

## Testing and evidence

| Check | Observed result |
|---|---|
| Live model call | Agent ran against the existing gpt-4.1 deployment |
| Tool invocation | `submit_claim` called with recipient, subject and itemized body |
| Arithmetic | Total of 215.40 matched the three expense items |
| Side effects | Simulated email printed; no email sent |

## Known limitations

- The lab's VS Code project-creation and gpt-5 deployment steps were replaced by reuse of existing resources.
- A single prompt and dataset were tested.
- The planned carrier-performance adaptation remains unbuilt.

## What I learned

`FoundryChatClient` connects the Agent Framework to a model in a Foundry project. The `@tool` decorator exposes a Python function and its argument descriptions to the model, and `agent.run` handles the model-tool loop, running requested tools locally.

## Next steps

- Build the carrier on-time performance agent adaptation.
- Add an approval step before any tool with real effects.

## Security and responsible AI

Authentication uses the Azure CLI identity; no API key is stored. The tool is deliberately side-effect free. Endpoints and environment files are excluded from this repository.

## Attribution

Based on Microsoft Learning's [Develop an Azure AI agent with the Microsoft Agent Framework SDK](https://microsoftlearning.github.io/mslearn-ai-agents/Instructions/Exercises/07-agent-framework.html). Code completion and the run used AI assistance under the learner's direction.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
