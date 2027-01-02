<!-- Generated from curriculum JSON. Do not edit. -->

# LangChain tool-using agent integration

Module: Modern Ai · Topic ID: `modern-ai-013`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Contrast a deterministic workflow with a tool-calling agent.
- Create an agent using LangChain and a restricted tool registry; test bounded execution and invalid tool calls.

## Prerequisites

- llm-016
- modern-ai-008
- modern-ai-011

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local practice fixture: A local catalog of six fictitious dataset records and scripted model responses requesting allowed and disallowed tools. No internet or paid API.

## Practical implementation

- Build a read-only lookup tool with validated input and a LangChain agent using an injectable local/fake model.
- Set a maximum step/recursion budget, test a failing tool and an unknown tool; require explicit human approval before any future side effects.

## Acceptance criteria

- Save a trace of the correct tool call and a blocked or failed call, plus tests proving termination and no unapproved actions.
- Record the framework version; separate model decisions from deterministic tool validation.
- Record commands, environment, actual observed results and at least one failure case; do not claim unrun tests passed.

## Conceptual questions

- When is a deterministic workflow preferable to an agent?
- Why are model-generated tool arguments untrusted?

## Interview questions

- Explain how to constrain an agent that has access to third-party tools.

## Independent coding challenges

- Add a second read-only tool and verify that a malicious or invalid argument is rejected.

## Official documentation

- [LangChain agents](<https://docs.langchain.com/oss/python/langchain/agents>)
- [LangGraph Graph API](<https://docs.langchain.com/oss/python/langgraph/graph-api>)

## Primary video

- [Create your first AI agent with LangChain: Complete course for beginners](<https://www.youtube.com/watch?v=p9uBCprzYUU>) · Pentiminax · Runtime not confirmed
  - Connect a model, define tools, invoke an agent and read the output.
  - Scope: The video uses OpenRouter; avoid real keys and provider billing. Follow the current LangChain agents docs and use a deterministic model stub.

Next in this module: [Model Context Protocol (MCP) client and server](<modern-ai-014.md>)

[Source JSON](../../../curriculum/lessons/modern-ai-013.json)
