<!-- Generated from curriculum JSON. Do not edit. -->

# Backpropagation

Module: Deep Learning · Topic ID: `deep-learning-005`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Backpropagation and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Loss functions](<deep-learning-004.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Backpropagation calculus | Deep Learning Chapter 4](<https://www.youtube.com/watch?v=tIeHLnjs5U8>) · 3Blue1Brown · 10:17
  - Scope: Chain rule and backpropagation derivatives; derive and implement the tiny MLP gradients.

## Optional alternatives

- [Neural Networks Pt. 2: Backpropagation Main Ideas](<https://www.youtube.com/watch?v=IN2XmBhILt4>) · StatQuest with Josh Starmer · 17:33
  - Scope: Introduces chain-rule intuition before tensor implementations.

## Official documentation

- [Automatic differentiation with torch.autograd](<https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html>)

## Practice data

- Local synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Derive and implement gradients for a tiny MLP
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How does the chain rule enable backpropagation?

## Interview questions

- Explain your design choices and limitations for Backpropagation using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Optimizers](<deep-learning-006.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-005.json)
