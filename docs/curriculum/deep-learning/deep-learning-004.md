<!-- Generated from curriculum JSON. Do not edit. -->

# Loss functions

Module: Deep Learning · Topic ID: `deep-learning-004`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Loss functions and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Computational graphs](<deep-learning-017.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Loss Functions: What Are We Minimizing? — Practical PyTorch | 1.6](<https://www.youtube.com/watch?v=XAOZ78NXRyM>) · Glass Box Computing · 11:38
  - Scope: Practical PyTorch MSE and cross-entropy, including correct logits. Compare their gradient norms in the existing experiment.

## Optional alternatives

- [Neural Networks Part 6: Cross Entropy](<https://www.youtube.com/watch?v=6ArSys5qHAU>) · StatQuest with Josh Starmer · 9:31
  - Scope: The video explains categorical cross-entropy; the PyTorch readings document the different inputs and targets each loss expects.

## Official documentation

- [CrossEntropyLoss](<https://docs.pytorch.org/docs/2.16/generated/torch.nn.CrossEntropyLoss.html>)
- [PyTorch: MSELoss](<https://docs.pytorch.org/docs/stable/generated/torch.nn.modules.loss.MSELoss.html>)

## Practice data

- Local synthetic or permitted public data: If not otherwise specified, generate or sample 128 input/target pairs with seed 42. Use CPU and batches of 8–16 as the baseline; record input dimensions and hold out evaluation examples before training.

## Practical implementation

- On the same classification examples, compute cross-entropy with raw logits and class indices, then compute MSE with the corresponding softmax probabilities and one-hot targets. Compare gradient norms with the same batch reduction and explain the difference in scale.
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why should raw logits enter cross-entropy?

## Interview questions

- Explain your design choices and limitations for Loss functions using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Backpropagation](<deep-learning-005.md>)

[Source JSON](../../../curriculum/lessons/deep-learning-004.json)
