<!-- Generated from curriculum JSON. Do not edit. -->

# Tool calling and agent evaluation

Module: Modern Ai · Topic ID: `modern-ai-008`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Tool calling and agent evaluation and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Diffusion model fundamentals](<modern-ai-007.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Tool Calling with LangChain](<https://www.youtube.com/watch?v=zCwuAlpQKTM>) · LangChain · 7:28
  - Tool declaration, invocation and returned tool outputs
  - Scope: Implementation focus; add mock-tool failure and trace evaluation in the exercise.

## Official documentation

- [LangChain: Tools](<https://docs.langchain.com/oss/python/langchain/tools>)
- [LangSmith: Evaluate an agent](<https://docs.langchain.com/langsmith/evaluate-complex-agent>)

## Practice data

- Local synthetic or permitted public data: If the task does not name data, construct a fixed local fixture of 12 representative inputs, with held-out cases and one expected failure. Use simulated services or a small model; no paid call is required.

## Practical implementation

- Build a sandboxed calculator tool interface with schema validation and test failures
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why must tool outputs be treated as untrusted?

## Interview questions

- Explain your design choices and limitations for Tool calling and agent evaluation using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [AI safety and responsible use](<modern-ai-009.md>)

[Source JSON](../../../curriculum/lessons/modern-ai-008.json)
