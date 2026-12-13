# ATHENA development roadmap

The proposed sequence below is gated by tests. Record results and remaining limitations in DEVELOPMENT_LOG.md before moving on. Technology choices beyond the starter are proposals.

## Semester 1 — Personalized learning assistant

| Version | Scope | Evidence required |
|---|---|---|
| V0.1 | React, Vite, FastAPI, diagnostic chat and browser speech controls | Build, live health, validation, CORS, preview, microphone, reload and offline checks |
| V0.2 | AI Brain, real text generation, general knowledge, tone and short-term context | See implementation plan below |
| V0.3 | Voice conversations with transcription, spoken replies, interruption and preview before saving | Test Male, Female and Neutral choices, Slow, Medium and Fast pace, permission denial and text fallback. Verify actual speaker support |
| V0.4 | Authentication, MySQL profiles, preferences and user-controlled persistent memory | Restart, sign out, delete memories and verify isolation between two accounts |
| V0.5 | Document uploads, extraction, chunking, embeddings and ChromaDB retrieval with citations | Verify page references, unsupported questions, document deletion and cross-user isolation |
| V0.6 | Dynamic visual explanations, diagrams and graphs from validated structured output | Compare chart values with source data and reject malformed or executable output |
| V0.7 | Basic User Digital Twin with goals, attempts and per-skill mastery. NetworkX prerequisite graph and Bayesian Knowledge Tracing (BKT) | Replay known answer sequences, check posterior probabilities by hand and detect graph cycles |
| V0.8 | Adaptive assessments, gap detection and personalized learning roadmaps | Simulate two learners, verify prerequisite order and explain how new evidence changes recommendations |
| V1.0 | Semester integration and evaluation baseline | Demonstrate a document-grounded lesson, assessment, saved progress and revised plan after login |

## V0.2 — ATHENA AI Brain implementation plan

Start after V0.1 acceptance. Keep POST /api/chat and the current React composer. Defer database memory, RAG, streaming and voice providers.

1. Compare a local CPU model with an approved free hosted option using synthetic prompts. Measure RAM on the 16 GB laptop, time to first answer, answer quality, data exposure and quota. Record the choice before installing a runtime or sending user data. Obtain approval for paid use or architectural changes.
2. Define a Python provider interface taking ordered messages and returning generated text. Implement one adapter. Load model, provider, timeout and optional key from server environment variables. Document variable names in a placeholder-only example. Keep API health separate from model readiness.
3. Build instructions on the server for Friendly, Professional, Strict and Sarcastic tones. Accept only user and assistant history from the client, limit turns and total length, and discard oldest pairs first. Keep history in React memory with a clear action. This supports follow-ups without storing personal data across sessions.
4. Return mode=ai only after real generation. Display mode from the response. Keep diagnostics explicitly labeled. Handle missing configuration, rate limits, timeouts and upstream failures with safe errors and preserve retry input. Never silently substitute a sample.
5. Test adapter contracts with fixtures confined to tests. Cover invalid roles, context limits, reset, tone selection, missing key, 429, timeout and failure redaction. Rebuild and check client assets for credential leakage using a dummy marker.
6. Run a real model conversation using a general knowledge question and a follow-up referring to the first answer. Verify factual accuracy, each tone, clear-session isolation and provider outage behavior. Log model, latency, cost and pass/fail without secrets or private transcripts.

**Viva rationale** — The adapter isolates vendor-specific authentication and response formats. HTTP fits one complete reply per request. Consider WebSockets when streaming or bidirectional audio needs justify the added connection state. BKT will estimate skill mastery from scored attempts independently of conversational fluency.

## Semester 2 — Advanced interaction and evaluation

| Stage | Scope | Evidence required |
|---|---|---|
| 2.1 | Consent-based screen sharing, capture indicator and stop control | Verify selected surface, cancellation and immediate capture shutdown |
| 2.2 | OCR, multimodal screen understanding and screen-aware voice conversations | Compare answers to known screen content and discard stale frames on stop |
| 2.3 | Advanced Digital Twin, evolving knowledge graphs and dynamic difficulty | Replay longitudinal histories and explain difficulty changes |
| 2.4 | Curriculum optimization with proposed Google OR-Tools | Check time budgets, prerequisites and infeasible schedules |
| 2.5 | Interview preparation, professional skills and advanced voice turn-taking | Score mock sessions against a rubric and test interruption recovery |
| 2.6 | Privacy and security review, deployment and recovery | Verify access controls, retention, deletion, secret handling, backups and rollback |
| 2.7 | Research evaluation and final documentation | Compare adaptive and fixed learning paths using pre/post scores, completion, latency and user feedback. Document consent, limitations, architecture, setup and viva demonstration |
