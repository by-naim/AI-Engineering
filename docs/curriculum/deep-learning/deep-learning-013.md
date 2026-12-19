<!-- Generated from curriculum JSON. Do not edit. -->

# GPU memory and mixed precision

Module: Deep Learning · Topic ID: `deep-learning-013`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain GPU memory and mixed precision and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [TensorFlow and Keras basics](<deep-learning-012.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Walkthrough: Mixed Precision Training of GNMT with PyTorch](<https://www.youtube.com/watch?v=Dkzp05cpdpw>) · NVIDIA Developer · 5:24
  - Focus on the mixed-precision changes and resulting memory and training-time comparison.
  - Scope: Legacy implementation; use the current PyTorch AMP recipe for autocast and GradScaler.

## Official documentation

- [Automatic mixed precision recipe](<https://docs.pytorch.org/tutorials/recipes/recipes/amp_recipe.html>)

## Practice data

- Local synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Measure memory usage with different batch sizes and optional AMP on available GPU
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why can mixed precision require loss scaling?

## Interview questions

- Explain your design choices and limitations for GPU memory and mixed precision using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Experiment reproducibility](<deep-learning-014.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-013.json)
