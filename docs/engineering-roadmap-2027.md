# AI Engineering in 2027: skill gap audit and practical path

The goal is a job/internship-ready AI/ML engineer with a deep-learning and
computer-vision specialization **and** the ability to ship AI applications.
This is an extension of the existing curriculum, not a replacement. The
learner's current ML topic remains the default starting point.

## Audit of the five-step application-engineering roadmap

The January 1, 2027 video [AI Engineer in 2027](https://www.youtube.com/watch?v=JvCZvAlqox4)
was supplied by the learner. Its description is used as a skill checklist;
its job-posting sample, runtime, affiliate courses and career-market claims
were not independently audited. No paid course is required.

| Skill | Existing coverage | Action |
| --- | --- | --- |
| Python, OOP, SQL, math | foundations-001/002/009/010/006–008 | Retain; practice first |
| Git, shell, environments | No explicit lesson | foundations-011/012 |
| HTTP, FastAPI, automated testing | Inference interface (applied-ai-004) is not a REST/API implementation lesson | foundations-013/014/015 |
| LLM tokens, context, training, inference | llm-001–003, 005–007, 009–015; nlp-008 | Retain |
| Prompt engineering and structured output | llm-004 | Retain |
| Hosted LLM APIs and robust client | Local Hugging Face inference and prompt output only partially cover this | llm-016 |
| Embeddings, vector DB, RAG, retrieval quality | rag-001–012; nlp-010 | Retain |
| Tool calling, LangGraph, agent evaluation | modern-ai-008/011, llm-008, rag-012 | Retain; add practical LangChain integration (modern-ai-013) |
| Model Context Protocol | No explicit lesson | modern-ai-014 |
| Model evaluation, tracking, monitoring, reproducibility | machine-learning-013/030/034/041, deep-learning-014/026, applied-ai-001–010 | Retain |
| Docker, deployment, CI/CD | Existing profiling, packaging, batching and artifact testing are necessary but not sufficient | applied-ai-011/012 |
| End-to-end LLM service traces, cost and regression | rag-012 covers retrieval observability | applied-ai-013 |
| Interview and project portfolio | career-001–010, ML/DL/CV independent projects | Retain; see milestones below |

The new roadmap has 186 lessons in the same ten modules: 175 unchanged
lessons and 11 additional lessons. New topics are appended to existing
modules without renaming or reordering previous topics. All eleven new
lessons have optional direct videos, official readings, a small practice
fixture, acceptance evidence and interview/coding challenges. Two include
additional optional videos. Video metadata and documentation relevance were
checked using public web indexing; exact playback and video runtime were
not tested. The references are learning material, not endorsements.

## Recommended order for Naim

1. **Current track:** continue Machine Learning; do not restart. Practice
   Python functions, OOP and debugging when blocked.
2. **Engineering bridge (parallel, one small session at a time):**
   foundations-011 (Git), -012 (Linux/venv), -013 (HTTP), -014 (FastAPI),
   -015 (tests). If already competent at Git or Linux, demonstrate the
   minimum acceptance criteria instead of watching tutorials. Return to
   current ML practice afterward.
3. **Specialization:** deep learning, PyTorch, computer vision including
   YOLO, tracking, dataset quality and reproducible evaluation.
4. **LLM application track:** llm-002, llm-003, llm-004, llm-016, llm-008
   (review transformer foundations first); RAG rag-001 through rag-008 and
   rag-012; modern-ai-008, modern-ai-011, modern-ai-013, modern-ai-014.
   This is a suggested study subset, not a replacement for the complete
   curriculum or a bypass of assessments.
5. **Production:** applied-ai-004/008 first, then applied-ai-011/012/013,
   plus applied-ai-005/010. Keep DSA and English interview practice parallel.

## Three portfolio milestones

Reuse your interests rather than starting unrelated projects:

- **ML inference service:** small sklearn pipeline with held-out metrics,
  a typed FastAPI endpoint, negative tests, Docker and documented rollback.
- **Computer vision service:** an independent local image/video model
  demo with dataset audit, baseline comparison, latency and limitations;
  reuse permitted public or synthetic data and do not publish sensitive images.
- **Dataset discovery assistant:** local synthetic/public dataset catalog,
  RAG with citations and retrieval metrics, a read-only tool, bounded
  agent/MCP integration, redacted traces, a regression test set and honest
  cost/latency measurements. Do not modify OpenDatasets production during a
  learning exercise. No paid API, GPU or cloud deployment is required.

For every milestone, preserve a reproducible README, actual test output,
failure cases and limitations. AI-generated code is allowed as assistance;
understand, run, modify, debug and test it rather than counting generated
code as mastery.

## Telegram use

- `/search FastAPI` or `/goto foundations-014` to select the FastAPI lesson.
- `/checklist foundations-014` for practice evidence and related topics.
- `/back` to return to the previous topic; `/practiced`, `/quiz`,
  `/assessed yes` and `/next` keep their existing meaning.
- Use `practice/MODULE/TOPIC_ID/` e.g. `practice/foundations/foundations-014/app.py`.
  Static Python/notebook indicators are not proof of a correct deployment.
  Git commands, shell, Dockerfiles and CI YAML remain manual checklist
  evidence; no new infrastructure or paid API is involved.
- Existing reminder settings and private progress remain in the same SQLite
  database. A one-time upgrade preserves an implicitly selected earlier
  topic if new topics would move it. Newly added topics start uncompleted.
  New learning content is only live when the existing worker is updated.
