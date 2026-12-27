<!-- Generated from curriculum JSON. Do not edit. -->

# CNN fundamentals

Module: Deep Learning · Topic ID: `deep-learning-008`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain CNN fundamentals and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Regularization and normalization](<deep-learning-007.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Pytorch CNN example (Convolutional Neural Network)](<https://www.youtube.com/watch?v=wnK3uWv_WkU>) · Aladdin Persson · 10:19
  - Scope: PyTorch CNN coding example; use the same approach independently on FashionMNIST.

## Optional alternatives

- [Neural Networks Part 8: Image Classification with Convolutional Neural Networks (CNNs)](<https://www.youtube.com/watch?v=HGwBXDKFk9I>) · StatQuest with Josh Starmer · 15:23
  - Scope: Focuses on CNN intuition.

## Official documentation

- [Conv2d](<https://docs.pytorch.org/docs/2.16/generated/torch.nn.Conv2d.html>)

## Practice data

- Local synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Train a small CNN on FashionMNIST
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How do stride and padding affect output size?

## Interview questions

- Explain your design choices and limitations for CNN fundamentals using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Learning rate schedules](<deep-learning-020.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-008.json)
