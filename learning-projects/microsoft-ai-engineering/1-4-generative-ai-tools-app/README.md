# Generative AI App with Tools (AI-103 Lab 1.4)

> A Python travel assistant that uses hosted web search for current destination information and file search for brochure-backed company offerings.

## Project status

**Status:** Complete - playground comparison, Python web search, brochure retrieval and temporary-resource cleanup verified

**Context:** Microsoft AI-103 exercise 1.4; shared implementation with [DAX #3](../../ai-engineering-bootcamp/03-generative-ai-tools-app/)

**Lab run:** 11 December 2026, own Azure subscription

## Problem

General model knowledge is not enough for current events or company-specific hotel offerings. Answers need sources appropriate to each question.

## Solution

Compared a travel question in Foundry with and without web search, then ran a Python Responses API app using `web_search` and `file_search`. Six official lab brochures were indexed in a temporary vector store. A follow-up about hotels reused the previous response ID to retain the San Francisco context.

The [shared DAX tools project](../../ai-engineering-bootcamp/03-generative-ai-tools-app/) holds the canonical code; this page records the AI-103 run without duplicating the implementation.

## Architecture

Console question -> Responses API -> deployed model -> web search or brochure vector store -> answer with sources. Follow-ups link to the previous response; exiting deletes the temporary store and uploaded files.

## Technologies

- Python 3.13.14; OpenAI SDK 3.33.0; azure-identity 1.17.1; python-dotenv 1.2.4
- Existing compatible `gpt-4.1` deployment
- Entra ID via `DefaultAzureCredential`
- Hosted `web_search`, `file_search`, file uploads and vector stores

## Key capabilities

- Grounding in current web information and supplied documents
- Automatic tool choice with explicit tool-status output
- Brochure citations and public source URLs
- Follow-up context through `previous_response_id`
- Temporary resource cleanup and incomplete-response handling

## Repository structure

Canonical implementation: [`src/tools_app.py`](../../ai-engineering-bootcamp/03-generative-ai-tools-app/src/tools_app.py), with project-root `.env.example`, `requirements.txt` and local-only `brochures/`.

## Setup

Follow the [shared setup instructions](../../ai-engineering-bootcamp/03-generative-ai-tools-app/#setup). Download the six official brochure PDFs from the [Microsoft starter folder](https://github.com/MicrosoftLearning/mslearn-ai-studio/tree/main/labfiles/tools/python/tools-app/brochures) into the shared project's local `brochures/` directory. Configure the Azure OpenAI endpoint and deployment name in its private `.env`, and sign into the intended Azure account.

```powershell
python src/tools_app.py
```

## Demonstration

1. Ask: `What's happening in San Francisco next month?`
2. Follow up: `What hotels does Margie's Travel offer there?`
3. Inspect the Tools and Source lines.
4. Enter `quit` and check the cleanup messages.

The hotel answer identified **The Lombard Hotel** and **The Wharf Hotel**, matching the San Francisco brochure.

## Design decisions

Reused an existing compatible model instead of deploying the current guide's named model. Completion is based on the demonstrated exercise outcomes. Brochure PDFs and real configuration are kept local.

The app loads configuration relative to its project root, prints Unicode safely on Windows, allows up to 4,000 output tokens, and reports incomplete responses while keeping interactive chat open. It only advances conversation state for completed responses.

## Testing and evidence

| Check | Evidence on 11 December 2026 |
|---|---|
| Playground baseline | Learner confirmed reviewing the answer without web search |
| Playground web search | Repeated New York question produced source citations and a Web search label; learner confirmed review |
| Brochure indexing | Six of six official PDFs indexed |
| Python web search | Completed web-search call with source URLs |
| Python follow-up | Completed file-search call citing `San Francisco Brochure.pdf`; both hotel names matched the local document |
| Cleanup | Temporary vector store deleted; six of six uploaded files removed |
| Learner run | Learner confirmed both searches worked and cleanup completed after the output-limit fix |

Automated tool-specific tests and a two-question interactive-path test passed. The learner's initial run stopped with an incomplete response under the 700-token cap; that issue was corrected before the final successful run. An earlier Windows Unicode-output issue was also fixed. These checks verify retrieval and cleanup, not the accuracy of every web-derived event or date.

## Known limitations

- Web content and answers vary; citations still need review.
- The app is a learning prototype without persistent local history or production telemetry.
- Store expiry does not replace explicit uploaded-file cleanup. Forced termination or API errors may require manual cleanup.
- The transport/supply-chain adaptation remains planned.
- Course and exam completion are separate from this lab tracker.

## What I learned

- Web search addresses freshness; file search addresses organisation-specific knowledge.
- A retrieved answer should show which tool and source supported it.
- Follow-up context connects a destination question to a brochure question.
- Output limits and temporary-resource lifecycle affect whether a demo succeeds reliably.

## Next steps

- Continue to Lab 1.5.
- Later adapt the grounding workflow to freight documents and operational questions.

## Security and responsible AI

Used Entra authentication and official lab PDFs. Real endpoints, account identifiers, credentials and generated resource/response IDs are excluded. Course brochures are referenced rather than redistributed. Web search and hosted conversation state process the supplied prompts; use non-sensitive lab input.

## Attribution

Based on Microsoft Learning's [Create a generative AI app that uses tools](https://microsoftlearning.github.io/mslearn-ai-studio/Instructions/Exercises/04a-use-own-data.html) and [starter repository](https://github.com/MicrosoftLearning/mslearn-ai-studio). Lab-guided code was prepared with AI assistance and exercised by the learner. See upstream source for its licence.

## Licence

No project-specific licence granted for this adaptation; all rights reserved, subject to upstream rights.
