<!-- Generated from curriculum JSON. Do not edit. -->

# Activation functions

Module: Deep Learning · Topic ID: `deep-learning-016`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Activation functions and its tradeoffs
- Implement and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [PyTorch tensors and autograd](<deep-learning-002.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Activation Functions in Deep Learning | Sigmoid, Tanh and Relu Activation Function](<https://www.youtube.com/watch?v=7LcUkgzx3AY>) · CampusX · 44:51
  - Scope: Sigmoid, tanh and ReLU; compare them and GELU using the official documentation.

## Optional alternatives

- [Neural Networks Pt. 3: ReLU In Action!!!](<https://www.youtube.com/watch?v=68BZ5f7P94E>) · StatQuest with Josh Starmer · 8:58
  - Scope: A focused ReLU explanation; compare smooth functions in the reading.

## Official documentation

- [PyTorch activation functions and operators](<https://docs.pytorch.org/docs/2.16/nn.functional.html>)

## Practice data

- Synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Compare ReLU GELU sigmoid and tanh gradients
- Record results, limitations and one edge-case test.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Explain the core mechanism of Activation functions.

## Interview questions

- Explain when to use Activation functions and its limitations.

## Independent coding challenges

- Compare ReLU GELU sigmoid and tanh gradients without copying a tutorial.

Next in this module: [Computational graphs](<deep-learning-017.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-016.json)
