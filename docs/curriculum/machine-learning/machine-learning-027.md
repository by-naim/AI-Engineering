<!-- Generated from curriculum JSON. Do not edit. -->

# DBSCAN

Module: Machine Learning · Topic ID: `machine-learning-027`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain DBSCAN and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Hierarchical clustering](<machine-learning-026.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Cluster two moons with DBSCAN and vary eps
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How does DBSCAN identify noise?

## Interview questions

- Explain your design choices and limitations for DBSCAN using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [DBSCAN](<https://scikit-learn.org/stable/modules/clustering.html#dbscan>)

## Primary video

- [DBSCAN Clustering Algorithms | Density Based Clustering | How DBSCAN Works | CampusX](<https://www.youtube.com/watch?v=1_bLnsNmhCI>) · CampusX · 34:16
  - 25:21–28:55 DBSCAN demo; 28:56–32:40 limitations
  - Scope: DBSCAN explanation and demo; vary epsilon and observe noise labels.

## Optional alternatives

- [DBSCAN Clustering Easily Explained with Implementation](<https://www.youtube.com/watch?v=C3r7tGRe2eI>) · Krish Naik · Runtime not confirmed
  - Scope: Density-based clustering implementation; vary eps and min_samples independently.
- [Clustering with DBSCAN, Clearly Explained!!!](<https://www.youtube.com/watch?v=RDZUdRSDOok>) · StatQuest with Josh Starmer · 9:29
  - Scope: Creator-index verification; playback not tested.

Next in this module: [PCA](<machine-learning-028.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-027.json)
