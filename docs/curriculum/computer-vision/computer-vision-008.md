<!-- Generated from curriculum JSON. Do not edit. -->

# Object tracking

Module: Computer Vision · Topic ID: `computer-vision-008`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Object tracking and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Segmentation metrics](<computer-vision-015.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Multi-Object Tracking Made Easy | Trackers CLI + RF-DETR | Live Demo + Q&A (Feb 19th)](<https://www.youtube.com/watch?v=u0k2dTZ0vfs>) · Roboflow · 71:55
  - Focus on the tracking demo and detection-to-track association; skip Q&A.
  - Scope: This video is a starting point; validate coverage with the focused reading and independent exercise.

## Official documentation

- [Ultralytics: Multi-Object Tracking](<https://docs.ultralytics.com/modes/track/>)

## Practice data

- Local synthetic or permitted public data: If the task does not specify a dataset, generate 24 small images or short frame sequences with NumPy seed 42. Label the required boxes, masks, points or events; split by sequence or simulated subject, not adjacent frames.

## Practical implementation

- Track moving synthetic objects using centroid association
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- What causes identity switches?

## Interview questions

- Explain your design choices and limitations for Object tracking using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Video analysis](<computer-vision-009.md>)

[Source JSON](../../../curriculum/lessons/computer-vision-008.json)
