<!-- Generated from curriculum JSON. Do not edit. -->

# Sequence models

Module: Deep Learning · Topic ID: `deep-learning-009`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Sequence models and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Training diagnostics](<deep-learning-022.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Recurrent Neural Network | Forward Propagation | Architecture](<https://www.youtube.com/watch?v=BjWqCcbusMM>) · CampusX · 41:44
  - Scope: Recurrent network forward propagation and hidden-state architecture; consult PyTorch GRU documentation for the task.

## Optional alternatives

- [Recurrent Neural Networks (RNNs), Clearly Explained!!!](<https://www.youtube.com/watch?v=AsNTP8Kwu80>) · StatQuest with Josh Starmer · 16:37
  - Scope: Focuses on recurrent sequence models rather than transformers.

## Official documentation

- [NLP from scratch: Translation with a sequence-to-sequence network and attention](<https://docs.pytorch.org/tutorials/intermediate/seq2seq_translation_tutorial.html>)

## Practice data

- Local synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Train a small GRU on synthetic sequences
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why do recurrent networks struggle with long dependencies?

## Interview questions

- Explain your design choices and limitations for Sequence models using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Attention and transformers](<deep-learning-010.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-009.json)
