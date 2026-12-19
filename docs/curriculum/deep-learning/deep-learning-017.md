<!-- Generated from curriculum JSON. Do not edit. -->

# Computational graphs

Module: Deep Learning · Topic ID: `deep-learning-017`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Computational graphs and its tradeoffs
- Implement and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Activation functions](<deep-learning-016.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [The spelled-out intro to neural networks and backpropagation: building micrograd](<https://www.youtube.com/watch?v=VMj-3S1tku0>) · Andrej Karpathy · 145:52
  - Watch from 1:17:32 (implementing backward for a whole expression graph) until the neural-net library starts at 1:43:55.
  - Scope: A scalar implementation makes the graph explicit; compare PyTorch tensors in the task.

## Official documentation

- [PyTorch autograd mechanics](<https://docs.pytorch.org/docs/2.16/notes/autograd.html#how-autograd-encodes-the-history>)

## Practice data

- Synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Implement scalar reverse-mode differentiation
- Record results, limitations and one edge-case test.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Explain the core mechanism of Computational graphs.

## Interview questions

- Explain when to use Computational graphs and its limitations.

## Independent coding challenges

- Implement scalar reverse-mode differentiation without copying a tutorial.

Next in this module: [Loss functions](<deep-learning-004.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-017.json)
