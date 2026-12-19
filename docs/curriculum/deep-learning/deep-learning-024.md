<!-- Generated from curriculum JSON. Do not edit. -->

# Autoencoders and variational autoencoders

Module: Deep Learning · Topic ID: `deep-learning-024`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Autoencoders and variational autoencoders and its tradeoffs
- Implement and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [RNN LSTM and GRU comparison](<deep-learning-023.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [MIT 6.S191 (2025): Deep Generative Modeling](<https://www.youtube.com/watch?v=SdTZAMDKrNY>) · Alexander Amini · 48:56
  - 8:17–34:05 (autoencoders, VAEs, and the reparameterization trick).
  - Scope: Compare reconstruction and KL terms directly in the exercise.

## Official documentation

- [Convolutional variational autoencoder](<https://www.tensorflow.org/tutorials/generative/cvae>)

## Practice data

- Synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Train a small autoencoder and inspect latent representations
- Record results, limitations and one edge-case test.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Explain the core mechanism of Autoencoders and variational autoencoders.

## Interview questions

- Explain when to use Autoencoders and variational autoencoders and its limitations.

## Independent coding challenges

- Train a small autoencoder and inspect latent representations without copying a tutorial.

Next in this module: [Gradient accumulation](<deep-learning-025.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-024.json)
