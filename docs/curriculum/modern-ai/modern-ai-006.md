<!-- Generated from curriculum JSON. Do not edit. -->

# CLIP and contrastive learning

Module: Modern Ai · Topic ID: `modern-ai-006`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain CLIP and contrastive learning and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Foundation models](<modern-ai-003.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [OpenAI CLIP: ConnectingText and Images (Paper Explained)](<https://www.youtube.com/watch?v=T9XSU0pKX2E>) · Yannic Kilcher · 48:06
  - Paired image-text training objective and zero-shot evaluation
  - Scope: Paper review; implement a small similarity experiment separately.

## Official documentation

- [OpenAI: Learning Transferable Visual Models From Natural Language Supervision](<https://arxiv.org/abs/2103.00020>)

## Practice data

- Local synthetic or permitted public data: If the task does not name data, construct a fixed local fixture of 12 representative inputs, with held-out cases and one expected failure. Use simulated services or a small model; no paid call is required.

## Practical implementation

- Compute image-text contrastive similarity with a small pretrained CLIP model
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why use negative pairs?

## Interview questions

- Explain your design choices and limitations for CLIP and contrastive learning using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Vision-language models](<modern-ai-004.md>)

[Source JSON](../../../curriculum/lessons/modern-ai-006.json)
