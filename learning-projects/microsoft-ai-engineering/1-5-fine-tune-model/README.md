# Fine-tune a Model in Microsoft Foundry (AI-103 Lab 1.5)

> Fine-tune gpt-4.1 on a small set of travel-assistant conversations, deploy it, and compare its style with the base model.

## Project status

**Status:** Complete - first (Developer-tier) training job was cancelled while still queued; retrained with Global training

**Context:** Microsoft AI-103 exercise 1.5 (lab guide episode 5)

**Lab run:** Baseline and first job 11 December 2026; retrained, deployed and compared 26 December 2026, own Azure subscription

## Problem

Prompting alone gives inconsistent tone and format. The lab shows when fine-tuning helps: teaching a model a consistent style from examples, rather than new knowledge.

## Solution

- Tested base gpt-4.1 in three modes (generic, travel and constrained system prompts) as the baseline.
- The first supervised job (11 December, Developer training) waited 6 days for GPUs and was cancelled without training.
- Retrained on 26 December with **Global** training on the same 10-example travel file. Deployed the tuned model on the **Developer** tier and ran the lab's Rome prompts against both models.

## Architecture

Training JSONL (10 chat examples) -> supervised fine-tuning job (gpt-4.1, Global training) -> fine-tuned model -> Developer-tier deployment -> side-by-side comparison with base gpt-4.1 under the same system prompt.

## Technologies

- Microsoft Foundry fine-tuning (supervised), gpt-4.1 (2025-04-14)
- OpenAI-compatible API with Entra ID; Azure CLI for deployment

## Key capabilities

- Supervised fine-tuning with automatic hyperparameters
- Developer-tier deployment: no hourly hosting fee, removed automatically after 24 hours
- Before/after comparison on identical prompts

## Repository structure

This page records the run. The training data, scripts and logs remain in the local lab workspace.

## Setup

Requires a Foundry resource in a fine-tuning region, the lab's training file, and an Azure CLI sign-in.

## Demonstration

| Prompt (constrained travel system prompt) | Base gpt-4.1 | Fine-tuned |
|---|---|---|
| Where in Rome should I stay? | 331 words: five-neighbourhood guide with headings | 62 words: upbeat Trastevere suggestion, ends with a question |
| Affordable restaurants for food lovers? | 285 words: three areas with bullets | 76 words: Testaccio, playful tone, offers food tours |
| Local delicacies to try? | 307 words: 15 dishes in 5 categories | 147 words: "Oh, you're in for a treat!", 7 dishes, ends with a question |

Both models named areas and dishes rather than businesses, as the system prompt requires.

## Design decisions

**Global instead of Developer training.** The lab's Developer training uses spare capacity; the first job never got a GPU. Global training started after about 12 minutes.

**Developer-tier deployment only.** Standard and Global Standard deployments of fine-tuned models carry an hourly hosting fee. The Developer tier charges tokens only and expires after 24 hours.

## Testing and evidence

| Check | Observed result |
|---|---|
| Training data | 10 examples, about 1,557 tokens per epoch |
| Job | Succeeded after 77 minutes total (about 16 minutes of actual training) |
| Hyperparameters (auto) | 10 epochs, batch size 1, LR multiplier 2.0 |
| Metrics | Training loss 4.26 at step 1, 0.006 at step 100; model evaluation passed |
| Deployment | Developer tier, Succeeded |
| Comparison | Tuned answers 2-5x shorter, consistently upbeat, always ending with a question |

## Known limitations

- With only 10 examples, the model largely memorised the style (near-zero loss). No validation set was used.
- The comparison is qualitative, over three prompts.

## What I learned

Fine-tuning changes how a model answers, not what it knows: the tuned model matched the training data's voice and format but gave less information per answer. Training is billed per token (here about 16k training tokens). Most elapsed time is queueing, setup and model registration, not training. Deployment type matters for cost: Developer for evaluation, Standard or Global Standard only when it's worth an hourly fee.

## Next steps

- Try the same approach on a consistent tone for carrier communications.

## Security and responsible AI

Entra ID throughout. Training data is the lab's synthetic travel conversations. The evaluation deployment expires automatically.

## Attribution

Based on Microsoft Learning's [Optimize generative AI model performance with Microsoft Foundry](https://microsoftlearning.github.io/mslearn-ai-studio/Instructions/Exercises/04b-finetune-model.html) and its training data. Scripts and comparison used AI assistance.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
