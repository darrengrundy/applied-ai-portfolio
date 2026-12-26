# Publish an Agent to Teams and Microsoft 365 Copilot (AI-103 Lab 2.5)

> Build a knowledge-grounded Foundry agent, then run the Teams and Microsoft 365 Copilot publishing flow up to a ready-to-sideload app package.

## Project status

**Status:** Complete (adapted) - publishing flow run to the Teams app package; install in Teams not possible because the personal tenant has no Teams licence

**Context:** Microsoft AI-103 exercise 2.5 (lab guide episode 11)

**Lab run:** Agent built 11 December 2026; publishing flow run 26 December 2026, own Azure subscription

## Problem

Employees use Teams and Copilot, not the Foundry portal. The lab shows how an agent built in Foundry is packaged and distributed into Microsoft 365.

## Solution

- `enterprise-knowledge-agent` (gpt-4.1) has the lab's Contoso instructions and file search over the two sample policies (IT security, remote work).
- Re-tested in the playground: the laptop password question was answered from `it_security_policy.txt`, with a citation.
- Ran **Publish -> Teams & Microsoft 365 Copilot** with the lab's descriptions and placeholder developer details, then used **Download & customize** to export the Teams app package.

## Architecture

Foundry agent (file search over policy documents) -> published agent endpoint -> Teams app package (manifest v1.29 + icons) -> sideload into Teams / Microsoft 365 Copilot (not possible in this tenant).

## Technologies

- Microsoft Foundry Agent Service (new Foundry), gpt-4.1, file search
- Teams app manifest v1.29 with `copilotAgents.customEngineAgents`

## Key capabilities

- Grounded answers with citations from uploaded documents
- One publishing flow for both Teams and Microsoft 365 Copilot
- Package scopes: personal, team, group chat and Copilot

## Repository structure

This page records the run. The app package, agent definition and IDs are not published.

## Setup

Requires a Foundry project with a chat model, the lab's two sample policy files, and a Microsoft 365 tenant with Teams (and custom app upload allowed) to complete the install.

## Demonstration

| Step | Result |
|---|---|
| Playground: "What are the password requirements for my laptop?" | 12+ characters with mixed character types, 90-day change, no reuse of last 5; cited it_security_policy.txt |
| Publish form | Name, version 1.0.0, short and full description, placeholder developer and URLs |
| Download & customize | teams-app.zip (6.3 KB): manifest.json, colour and outline icons |
| Manifest check | Schema v1.29; bot with personal/team/groupChat/copilot scopes; Copilot custom engine agent with an AI disclaimer; validDomains limited to the Microsoft sign-in host |

## Design decisions

**Stopped before Teams.** The personal tenant has no Teams licence. Rather than sign up for a trial or developer sandbox, the lab was taken as far as the downloadable package, which covers the Foundry-side publishing work.

**No Azure Bot Service.** The optional "Use Azure Bot service" setting failed because the subscription isn't registered for Microsoft.BotService. It was left off; the current flow produced the package without it.

## Testing and evidence

| Check | Observed result |
|---|---|
| Grounded answer | Correct, with citation |
| Package export | Downloaded and unpacked; manifest valid against the v1.29 schema reference |
| Teams install | Not attempted (no Teams in tenant) |
| Copilot | Not attempted (no Microsoft 365 Copilot licence) |

## Known limitations

- The agent was not installed or tested in Teams or Copilot.
- The package uses Foundry's default icons.

## What I learned

Publishing from Foundry generates a Teams manifest whose bot is also registered as a Copilot custom engine agent, so one package serves both. Individual scope needs no admin approval, while organisation scope does. Direct publish needs a Microsoft 365 tenant, and Download & customize is the route for admin-centre sideloading.

## Next steps

- Install the package in a tenant with Teams (trial or developer sandbox) and test the same questions in Teams.

## Security and responsible AI

Entra sign-in throughout. Only the lab's fictional Contoso policies were used. Placeholder developer details; IDs and the package are not published.

## Attribution

Based on Microsoft Learning's [Deploy agents to Microsoft Teams and Copilot](https://microsoftlearning.github.io/mslearn-ai-agents/Instructions/Exercises/05a-m365-teams-integration.html) and its sample policy documents. The portal was operated with AI assistance.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
