<!-- Generated from curriculum JSON. Do not edit. -->

# Attention and transformers

Module: Deep Learning · Topic ID: `deep-learning-010`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Attention and transformers and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Sequence models](<deep-learning-009.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [What is Self Attention | Transformers Part 2 | CampusX](<https://www.youtube.com/watch?v=XnGGmvpDLA0>) · CampusX · 23:21
  - Scope: Self-attention intuition; use the existing documentation to implement scaled attention and causal masking.

## Optional alternatives

- [Transformer Neural Networks, ChatGPT's foundation, Clearly Explained!!!](<https://www.youtube.com/watch?v=zxQyTK8quyY>) · StatQuest with Josh Starmer · 36:15
  - Study the attention and transformer block walkthrough.
  - Scope: An architectural explanation rather than a coding tutorial.

## Official documentation

- [MultiheadAttention](<https://docs.pytorch.org/docs/2.16/generated/torch.nn.MultiheadAttention.html>)

## Practice data

- Local synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- Implement scaled dot-product attention with a causal mask
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why divide attention scores by square root of key dimension?

## Interview questions

- Explain your design choices and limitations for Attention and transformers using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [RNN LSTM and GRU comparison](<deep-learning-023.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-010.json)
