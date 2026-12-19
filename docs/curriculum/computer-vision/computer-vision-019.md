<!-- Generated from curriculum JSON. Do not edit. -->

# Object detection architectures

Module: Computer Vision · Topic ID: `computer-vision-019`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Object detection architectures and its tradeoffs
- Implement and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Image augmentation and robustness](<computer-vision-018.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Stanford CS231N | Spring 2025 | Lecture 9: Object Detection, Image Segmentation, Visualizing](<https://www.youtube.com/watch?v=PTypu6GqEd4>) · Stanford Online · 73:43
  - Focus on the single-stage versus two-stage detector sections; stop at segmentation.
  - Scope: The video compares the number of detection stages; use the SSD and FCOS papers to compare anchor design within one-stage detectors.

## Official documentation

- [Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks](<https://arxiv.org/abs/1506.01497>)
- [SSD: Single Shot MultiBox Detector](<https://arxiv.org/abs/1512.02325>)
- [FCOS: Fully Convolutional One-Stage Object Detection](<https://arxiv.org/abs/1904.01355>)

## Practice data

- Synthetic or permitted public data: If the task does not specify a dataset, generate 24 small images or short frame sequences with NumPy seed 42. Label the required boxes, masks, points or events; split by sequence or simulated subject, not adjacent frames.

## Practical implementation

- Compare the outputs of anchor-based and anchor-free one-stage detectors such as SSD and FCOS on the same permitted images.
- Record results, limitations and one edge-case test.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How do the one-stage versus two-stage and anchor-based versus anchor-free distinctions differ? Use SSD, FCOS and Faster R-CNN as examples.

## Interview questions

- Explain when to use Object detection architectures and its limitations.

## Independent coding challenges

- Compare anchor-based and anchor-free detector outputs without copying a tutorial.

Next in this module: [Feature pyramids and multiscale features](<computer-vision-020.md>)

[Source JSON](../../../curriculum/lessons/computer-vision-019.json)
