<!-- Generated from curriculum JSON. Do not edit. -->

# Model compression and distillation

Module: Deep Learning · Topic ID: `deep-learning-027`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Model compression and distillation and its tradeoffs
- Implement and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Ablation studies](<deep-learning-026.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Lecture 10 - Knowledge Distillation | MIT 6.S965](<https://www.youtube.com/watch?v=tT9Lnt6stwA>) · MIT HAN Lab · 67:21
  - Focus on the teacher–student setup and distillation loss before the survey of advanced variants.
  - Scope: Distillation is one compression strategy; see the lesson readings for pruning and quantization.

## Official documentation

- [Knowledge distillation tutorial](<https://docs.pytorch.org/tutorials/beginner/knowledge_distillation_tutorial.html>)

## Practice data

- Synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Distill a small teacher into a student and compare size and accuracy
- Record results, limitations and one edge-case test.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Explain the core mechanism of Model compression and distillation.

## Interview questions

- Explain when to use Model compression and distillation and its limitations.

## Independent coding challenges

- Distill a small teacher into a student and compare size and accuracy without copying a tutorial.

Next in this module: [Self-supervised representation learning](<deep-learning-028.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-027.json)
