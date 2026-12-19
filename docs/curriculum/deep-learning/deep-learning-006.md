<!-- Generated from curriculum JSON. Do not edit. -->

# Optimizers

Module: Deep Learning · Topic ID: `deep-learning-006`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Optimizers and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Backpropagation](<deep-learning-005.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Deep Learning-All Optimizers In One Video-SGD with Momentum,Adagrad,Adadelta,RMSprop,Adam Optimizers](<https://www.youtube.com/watch?v=TudQZtgpoHk>) · Krish Naik · 101:55
  - Start with the SGD with momentum section, then jump to 1:28:52 (Adam Optimizer).
  - Scope: The lesson exercise compares them under controlled settings.

## Official documentation

- [torch.optim: optimization algorithms](<https://docs.pytorch.org/docs/2.16/optim.html>)

## Practice data

- Local synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Compare SGD, momentum and Adam on a small network
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- What are adaptive learning rates?

## Interview questions

- Explain your design choices and limitations for Optimizers using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Custom datasets and data loaders](<deep-learning-018.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-006.json)
