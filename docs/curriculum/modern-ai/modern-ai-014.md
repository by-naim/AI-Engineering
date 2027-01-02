<!-- Generated from curriculum JSON. Do not edit. -->

# Model Context Protocol (MCP) client and server

Module: Modern Ai · Topic ID: `modern-ai-014`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain MCP hosts, clients, servers, tools and resources, and the boundary between a protocol and an agent framework.
- Expose a local read-only tool and demonstrate discovery, invocation and error handling through the MCP SDK.

## Prerequisites

- foundations-013
- modern-ai-008
- modern-ai-013

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local practice fixture: A JSON file with three fictional dataset entries; use local stdio transport, no API keys, external connections, shell tools or paid accounts.

## Practical implementation

- Pin a compatible MCP Python SDK version. Implement a local server exposing one schema-validated read-only lookup tool.
- Write a minimal client or inspector session to initialize, list tools and call the valid tool. Try an invalid argument or unknown tool and verify safe failure.

## Acceptance criteria

- Save server/client code, protocol interaction output and failing case. Do not expose private filesystem access or accept tools from untrusted servers.
- Explain how authentication, least privilege and user approval would change a remote deployment; no remote deployment required.
- Record commands, environment, actual observed results and at least one failure case; do not claim unrun tests passed.

## Conceptual questions

- How does MCP differ from REST and proprietary tool-calling formats?
- Why is tool discovery not permission to perform arbitrary actions?

## Interview questions

- Describe the trust boundaries in an MCP client/server integration.

## Independent coding challenges

- Add one read-only tool and show that invalid arguments are rejected without modifying local data.

## Official documentation

- [MCP Python SDK server classes and version migration](<https://py.sdk.modelcontextprotocol.io/fastmcp/>)
- [MCP client development guide](<https://modelcontextprotocol.io/docs/2026-07-28/develop/build-client>)

## Primary video

- [Creating Your First MCP Server](<https://www.youtube.com/watch?v=FBO8HCEKu4A>) · Microsoft Reactor · Runtime not confirmed
  - Build a Python MCP server, inspect the tool and connect a client; skip external image generation.
  - Scope: The video is an older SDK example. Use the installed SDK version's official docs, and practise with a local read-only tool rather than the external image demo.

## Optional alternatives

- [Model Content Protocol Course from Hugging Face - MCP Course Introduction](<https://www.youtube.com/watch?v=p4q6LI-2yZ8>) · Hugging Face · Runtime not confirmed
  - MCP concepts and examples of SDK-based integrations.
  - Scope: Concept/course overview only; use official SDK docs for the actual implementation.

[Source JSON](../../../curriculum/lessons/modern-ai-014.json)
