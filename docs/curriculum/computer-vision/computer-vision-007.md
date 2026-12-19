<!-- Generated from curriculum JSON. Do not edit. -->

# Instance segmentation

Module: Computer Vision · Topic ID: `computer-vision-007`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Instance segmentation and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Semantic segmentation](<computer-vision-006.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Instance Segmentation in 12 minutes with YOLOv8 and Python](<https://www.youtube.com/watch?v=pFiGSrRtaU4>) · Roboflow · 12:15
  - 03:08–05:42 Pretrained inference; 09:16–11:05 Evaluation.
  - Scope: This video is a starting point; validate coverage with the focused reading and independent exercise.

## Official documentation

- [Ultralytics: Instance Segmentation](<https://docs.ultralytics.com/tasks/segment/>)

## Practice data

- Local synthetic or permitted public data: If the task does not specify a dataset, generate 24 small images or short frame sequences with NumPy seed 42. Label the required boxes, masks, points or events; split by sequence or simulated subject, not adjacent frames.

## Practical implementation

- Separate touching synthetic objects into instance masks
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How does instance segmentation differ from semantic segmentation?

## Interview questions

- Explain your design choices and limitations for Instance segmentation using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Segmentation metrics](<computer-vision-015.md>)

[Source JSON](../../../curriculum/lessons/computer-vision-007.json)
