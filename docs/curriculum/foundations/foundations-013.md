<!-- Generated from curriculum JSON. Do not edit. -->

# HTTP REST and JSON API clients

Module: Foundations · Topic ID: `foundations-013`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain request methods, paths, query parameters, headers, JSON and status codes.
- Write a client with explicit timeout, status handling and JSON validation.

## Prerequisites

- foundations-002
- foundations-012

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local practice fixture: Run a tiny mock HTTP server bound to 127.0.0.1 or a mocked transport returning JSON, 400, 429, timeout and invalid JSON. No external service is required.

## Practical implementation

- Implement GET with query parameters and POST with JSON; validate status before parsing.
- Add explicit timeouts and test 400, malformed JSON and a timeout. Do not retry a non-idempotent operation blindly.

## Acceptance criteria

- Save a runnable client and local fixture; demonstrate one 2xx, one 4xx and a timeout or parsing failure.
- Record commands, environment, actual observed results and at least one failure case; do not claim unrun tests passed.

## Conceptual questions

- How do GET and POST differ?
- Why must a client handle timeouts and unexpected response shapes?

## Interview questions

- Explain how a model-serving client should deal with rate limits and retries.

## Independent coding challenges

- Replace the real HTTP transport with a deterministic mock and reproduce all failures.

## Official documentation

- [Requests quickstart](<https://requests.readthedocs.io/en/latest/user/quickstart/>)
- [FastAPI request bodies](<https://fastapi.tiangolo.com//tutorial/body/>)

## Primary video

- [Python Requests Tutorial: Request Web Pages, Download Images, POST Data, Read JSON, and More](<https://www.youtube.com/watch?v=tb8gHvYlCFs>) · Corey Schafer · Runtime not confirmed
  - Request parameters, POST data and reading JSON.
  - Scope: Focus on GET, POST, response status and JSON; use a loopback mock rather than sending private data.

Next in this module: [FastAPI model-serving fundamentals](<foundations-014.md>)

[Source JSON](../../../curriculum/lessons/foundations-013.json)
