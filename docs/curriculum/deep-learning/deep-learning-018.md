<!-- Generated from curriculum JSON. Do not edit. -->

# Custom datasets and data loaders

Module: Deep Learning · Topic ID: `deep-learning-018`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Custom datasets and data loaders and its tradeoffs
- Implement and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Optimizers](<deep-learning-006.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [How to build custom Datasets for Images in Pytorch](<https://www.youtube.com/watch?v=ZoZHd0Zm3RY>) · Aladdin Persson · 8:18
  - Focus on the Dataset class and its DataLoader integration.
  - Scope: The example is image-specific; the pattern generalizes to other data.

## Official documentation

- [Datasets and DataLoaders](<https://docs.pytorch.org/tutorials/beginner/basics/data_tutorial.html>)

## Practice data

- Synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Build a custom PyTorch dataset and test batching
- Record results, limitations and one edge-case test.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Explain the core mechanism of Custom datasets and data loaders.

## Interview questions

- Explain when to use Custom datasets and data loaders and its limitations.

## Independent coding challenges

- Build a custom PyTorch dataset and test batching without copying a tutorial.

Next in this module: [Custom modules and layers](<deep-learning-019.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-018.json)
