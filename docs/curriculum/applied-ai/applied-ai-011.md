<!-- Generated from curriculum JSON. Do not edit. -->

# Docker and local AI service deployment

Module: Applied Ai · Topic ID: `applied-ai-011`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain container images, processes, ports, build context, and configuration.
- Package a lightweight CPU-only API with a reproducible image and a health check.

## Prerequisites

- foundations-012
- foundations-014
- foundations-015

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local practice fixture: Use the tiny FastAPI predictor and local requests. No GPU or cloud account. If Docker is unavailable, save the Dockerfile and clearly record that the image has not been built.

## Practical implementation

- Create a small Dockerfile, .dockerignore and pinned dependencies; avoid baking secrets into images and run as a non-root user.
- Build and run the container bound to localhost, verify /health and /predict and stop it. Try an invalid request or misconfiguration and document rollback.

## Acceptance criteria

- Save Dockerfile and measured build/start result with successful health check and one failure. If Docker is not available, record the blocker and do not claim completion until the container has been tested.
- Include an offline smoke-test script and explain image versioning.
- Record commands, environment, actual observed results and at least one failure case; do not claim unrun tests passed.

## Conceptual questions

- How does an image differ from a running container?
- Why use a health check and reproducible dependencies?

## Interview questions

- Explain your deployment and rollback plan for a small AI API.

## Independent coding challenges

- Rebuild from a clean checkout and run the same smoke tests.

## Official documentation

- [FastAPI in containers: Docker](<https://fastapi.tiangolo.com//deployment/docker/>)
- [FastAPI TestClient reference](<https://fastapi.tiangolo.com/reference/testclient/>)

## Primary video

- [Docker Tutorial for Beginners \[FULL COURSE in 3 Hours\]](<https://www.youtube.com/watch?v=3c-iBn73dDE>) · TechWorld with Nana · Runtime not confirmed
  - 01:58–19:40 container concepts; 42:02–57:15 local commands; 1:42:02 Dockerfile.
  - Scope: Older broad Docker course. Watch only container/image and Dockerfile chapters; use current FastAPI container docs. Do not follow the paid registry/cloud segment.

Next in this module: [CI/CD and safe releases for AI services](<applied-ai-012.md>)

[Source JSON](../../../curriculum/lessons/applied-ai-011.json)
