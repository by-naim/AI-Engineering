<!-- Generated from curriculum JSON. Do not edit. -->

# Checkpointing and resuming training

Module: Deep Learning · Topic ID: `deep-learning-021`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Checkpointing and resuming training and its tradeoffs
- Implement and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Learning rate schedules](<deep-learning-020.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [How to save and load models in Pytorch](<https://www.youtube.com/watch?v=g6kQl_EFn84>) · Aladdin Persson · 7:03
  - Scope: Also save scheduler/scaler/RNG state when exact continuation requires them.

## Official documentation

- [Saving and loading models](<https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html>)

## Practice data

- Synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Save and restore model optimizer and scheduler state
- Record results, limitations and one edge-case test.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Explain the core mechanism of Checkpointing and resuming training.

## Interview questions

- Explain when to use Checkpointing and resuming training and its limitations.

## Independent coding challenges

- Save and restore model optimizer and scheduler state without copying a tutorial.

Next in this module: [Training diagnostics](<deep-learning-022.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-021.json)
