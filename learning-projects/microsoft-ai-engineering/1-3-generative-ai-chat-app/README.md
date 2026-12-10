# Generative AI Chat App (AI-103 Lab 1.3)

> A Python console chat app demonstrating Chat Completions, Responses, conversation tracking, streaming and asynchronous calls with Microsoft Entra ID authentication.

## Project status

**Status:** Complete - lab stages run hands-on and shared streaming/async clients validated live

**Context:** Microsoft AI-103 exercise 1.3; shared implementation with [DAX #2](../../ai-engineering-bootcamp/02-generative-ai-chat-app/)

**Lab run:** 11 December 2026, own Azure subscription

## Problem

Connect a local Python application to a deployed Foundry chat model, preserve follow-up context and improve how responses are delivered.

## Solution

Completed the lab progressively in VS Code: Chat Completions, independent Responses requests, response-ID conversation tracking, streaming and a separate asynchronous client. The learner confirmed running each stage. The shared DAX implementation is the canonical published code; this page records the AI-103 rerun rather than duplicating the implementation.

## Architecture

Console input -> Python client -> Entra ID token / Azure OpenAI-compatible API -> deployed model -> complete or streamed output. Each follow-up passes the previous response ID.

## Technologies

- Python 3.13.14; OpenAI SDK 3.33.0; azure-identity 1.17.1; python-dotenv 1.2.4
- Microsoft Foundry deployment using `gpt-4.1`
- Azure CLI sign-in with `DefaultAzureCredential`

## Key capabilities

- Chat Completions and Responses API calls
- Follow-up context using `previous_response_id`
- Incremental output from `response.output_text.delta`
- Async client with `await client.responses.create`
- Clean client and credential shutdown

## Repository structure

Shared code and configuration live in [DAX #2](../../ai-engineering-bootcamp/02-generative-ai-chat-app/):

```text
src/chat_app.py       # streaming + conversation tracking
src/chat_async.py     # async + conversation tracking
.env.example         # placeholders only
requirements.txt
```

## Setup

From the shared project folder, follow its [setup instructions](../../ai-engineering-bootcamp/02-generative-ai-chat-app/#setup). Configure the Azure OpenAI endpoint including `/openai/v1/` and the exact deployment name in a local `.env`. Sign into the intended personal subscription with Azure CLI. No API key is needed for Entra authentication.

```powershell
python src/chat_app.py
python src/chat_async.py
```

## Demonstration

Learner exercises: ask about ELIZA, follow with "How does it compare to modern LLMs?", then repeat with streaming. In the async version, ask about the Turing test and follow up about modern LLMs. Type `quit` and press Enter to exit.

## Design decisions

Used an existing compatible `gpt-4.1` deployment instead of creating the model currently named by the guide. Completion records the demonstrated exercise outcomes. The precise original deployment constraint was not retained.

## Testing and evidence

All checks below were performed on 11 December 2026. Automated results are distinguished from learner-confirmed runs.

| Stage | Evidence | Result |
|---|---|---|
| Chat Completions | Live Python reply: `AI-103 Python chat OK`; learner supplied an ELIZA response screenshot | Passed |
| Responses API | Live Python reply: `AI-103 Python Responses OK`; learner confirmed the independent-request stage | Passed |
| Conversation tracking | Follow-up recalled synthetic word `platypus`; learner confirmed ELIZA follow-up exercise | Passed |
| Streaming and context | Final shared `chat_app.py` returned `OK`, then recalled `wombat`; learner confirmed streamed exercise | Passed |
| Async and context | Final shared `chat_async.py` returned `OK`, then recalled `echidna`; learner confirmed Turing-test exercise | Passed |
| Shutdown | Both final shared clients exited with `quit`, without an unclosed-session warning | Passed |

The shared clients were rechecked after limiting dotenv discovery to their own project and closing credential sessions. Published excerpts contain only synthetic test values. Original full learner conversations and screenshots are not included.

## Known limitations

- Context lasts within a running conversation; the app does not reload history after restart.
- Earlier Chat Completions and independent Responses stages were progressively replaced; canonical code retains the final streaming and async versions.
- This is a learning console app, not a production service. API-key fallback was not tested in this run.
- The transport/supply-chain adaptation remains planned. Completing this exercise does not complete the overall course or exam.

## What I learned

- Responses uses `input`, `instructions` and `output_text`.
- A follow-up needs a previous response ID to retain conversational context.
- Streaming displays text as it arrives; async awaits the SDK without blocking other coroutine work.
- A working deployment and a verified local Python connection are separate checks.

## Next steps

- Continue to Lab 1.4.
- Later adapt the chat to dispatch and booking questions with appropriate evaluation data.

## Security and responsible AI

Used Entra authentication. Real endpoints, account identifiers, tenant/subscription IDs, credentials and response IDs are excluded. Keep `.env` private. Hosted conversation state is used by the Responses API; avoid sensitive input in lab prompts.

## Attribution

Learning implementation based on Microsoft Learning's [Create a generative AI chat app](https://microsoftlearning.github.io/mslearn-ai-studio/Instructions/Exercises/03-foundry-sdk.html) and [mslearn-ai-studio repository](https://github.com/MicrosoftLearning/mslearn-ai-studio). See the source repository for its licence. The lab-guided code was prepared with AI assistance and exercised by the learner; it is not presented as an independently designed production application.

## Licence

No project-specific licence granted for this adaptation; all rights reserved, subject to upstream rights.
