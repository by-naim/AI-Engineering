<!-- Generated from curriculum JSON. Do not edit. -->

# Segmentation metrics

Module: Computer Vision · Topic ID: `computer-vision-015`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Segmentation metrics and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Instance segmentation](<computer-vision-007.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [173 - Intersection over Union (IoU) for semantic segmentation](<https://www.youtube.com/watch?v=0FmNxqLFeYo>) · DigitalSreeni · 14:53
  - Scope: Compute Dice and empty-mask cases separately.

## Official documentation

- [TorchMetrics segmentation mean IoU](<https://github.com/Lightning-AI/torchmetrics/blob/master/src/torchmetrics/segmentation/mean_iou.py>)
- [TorchMetrics Dice score](<https://github.com/Lightning-AI/torchmetrics/blob/master/src/torchmetrics/segmentation/dice.py>)

## Practice data

- Local synthetic or permitted public data: If the task does not specify a dataset, generate 24 small images or short frame sequences with NumPy seed 42. Label the required boxes, masks, points or events; split by sequence or simulated subject, not adjacent frames.

## Practical implementation

- Implement Dice and IoU with empty-mask handling
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How do macro and micro averaging differ?

## Interview questions

- Explain your design choices and limitations for Segmentation metrics using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Object tracking](<computer-vision-008.md>)

[Source JSON](../../../curriculum/lessons/computer-vision-015.json)
