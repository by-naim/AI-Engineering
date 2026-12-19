<!-- Generated from curriculum JSON. Do not edit. -->

# Weight initialization and gradient stability

Module: Deep Learning · Topic ID: `deep-learning-011`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Weight initialization and gradient stability and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Training loops](<deep-learning-003.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Building makemore Part 3: Activations & Gradients, BatchNorm](<https://www.youtube.com/watch?v=P6sfmUTpUmc>) · Andrej Karpathy · 115:57
  - 12:59–40:40 (saturated tanh and Kaiming initialization); 1:26:51–1:32:07 (activations and gradients).
  - Scope: Different sections from the normalization lesson.

## Official documentation

- [torch.nn.init: initialization algorithms](<https://docs.pytorch.org/docs/2.16/nn.init.html>)

## Practice data

- Local synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Compare initialization schemes and log gradient norms
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why do gradients vanish or explode?

## Interview questions

- Explain your design choices and limitations for Weight initialization and gradient stability using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Regularization and normalization](<deep-learning-007.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-011.json)
