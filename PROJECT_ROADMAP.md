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

### V0.2 local implementation status

Local generation, tone instructions, bounded follow-ups, clear conversation, readiness reporting and spoken answers implemented. The local adapter needs no provider key. Verify subjective tone and voice quality with the user before V0.3. Hosted comparison remains deferred. Keep the final provider choice open.

V0.2 update — Pulled incremental HTTP delivery and sentence playback forward after observing latency on longer lessons. Evaluate teaching accuracy separately from response timing. Reliable assessment remains in V0.8.

V0.3 microphone progress — Offline push-to-record English transcription integrated after browser recognition network errors. Verify physical input, device permissions and accuracy with the learner.

V0.3 speech accuracy — Local Whisper small.en validated on synthetic technical terms. Next compare real learner speech, noisy input, longer instructions and transcription latency.

V0.6 partial delivery — Interactive JDBC, stack and queue examples, linear vs quadratic growth, bounded bar charts and process flows added early. Broader model-directed diagrams and factual validation remain open.

V0.3 interruption — Stop reply and Mic can interrupt streaming. Simulated permission denial and text recovery verified. Physical microphone handoff and ambient-noise accuracy remain open.

V0.4 progress — Optional accounts, voice profile persistence and an explicit editable learning note passed isolated MySQL and browser checks. Pending local administrator provisioning and verification on the persistent service. No automatic transcript storage.

Hindi and Marathi remain experimental pending native-speaker checks, improved model accuracy and compatible spoken output.

Offline Hindi and Marathi speech fallback implemented. Native-speaker review and multilingual answer quality remain open. Keep Qwen2.5 as the selected engine.

Multilingual tutoring remains experimental. Require native-speaker evaluation for correctness and topic retention after a quiz. Evaluate a separate offline translation layer only after approval.

Translation pilot completed in isolation. Before adoption evaluate sentence-level translation, native speaker review and a stronger English reasoning baseline. Compare CPU and Metal with the same prompts and token limits if an M4 is available.

Hindi and Marathi chat trial now uses the offline translation bridge for user evaluation. Continue assessing factual accuracy, latency, follow-ups and mixed-language code before considering a permanent implementation.

Voice Lab pilot available in Settings. Compare English and Hindi Kokoro, Marathi MMS and Indic eSpeak baselines. Collect native-speaker preferences before enabling live neural narration. Evaluate sustained latency and memory with Qwen active before selecting a model.

Voice Lab favorites now drive live narration on the selecting browser. Check long conversation pacing and Marathi mixed-language transitions with the user. Cloud chat remains a design option only.

### Semester 1 English hybrid experiment
Local, Cloud and Automatic routing implemented for personal testing. Pause Hindi and Marathi pending quality evaluation. Compare English lessons for accuracy, time to first speech and follow-up quality before selecting a default. Keep planned document retrieval separate. Deployment remains in Semester 2.

### Semester 1 demo priorities
Verify English routing and voice first. Next demonstrate one cited document lesson (V0.5), then a short scored assessment with per-skill BKT updates and prerequisite-based recommendations (V0.7-0.8). Test each separately. Keep multilingual work paused and screen understanding in Semester 2.

### 14 December 2026 scope for 16 December submission
V0.5 demo uses in-memory lexical retrieval. Embeddings and ChromaDB remain pending. Prioritize live account, browser, document and voice acceptance on 15 December. Later Semester 1 assessment, mastery and roadmap milestones remain separate and incomplete.

V0.5 narration streams document responses with source excerpts. Pending acceptance on speakers for numbered answers, follow-ups and timing under CPU load.

V0.5 latency trial met the three-second backend goal on two synthetic follow-ups. First question and browser-to-speaker latency remain open.

V0.5 overview queries now sample across the uploaded document. Exhaustive chapter indexing remains pending.

Semester 1 assessment pilot. Document recall now supports page-backed feedback, round scoring and missed-only retries. Full adaptive assessment, persisted attempts, skill mapping, Bayesian Knowledge Tracing and prerequisite recommendations remain pending.

Semester 1 concept quiz replaces missing-word practice with ranked, local question generation and evidence-backed short answers. Open-ended grading and mastery tracking remain separate work.

V0.7 first increment. Per-term BKT estimates now persist with the account. Feedback and end-of-round review separate scored evidence from retries. Calibration, skill grouping, learner goals, prerequisite graph and personalized roadmap remain pending.

V0.7 second increment. Basic Digital Twin includes a learning goal, opt-in concept labels, recall groups and ten recent counted attempts. Prerequisite graph, goal-driven recommendations and calibration remain open. Semester 2 longitudinal modeling is separate.

V0.7 and V0.8 Semester 1 pilot. Interactive prerequisite paths and evidence-aware next tasks delivered for 20 curriculum topics. Pending evaluation on student material, broader curriculum coverage and end-to-end acceptance. Semester 2 optimization remains separate.

Semester 1 interaction update. Saved account voice and username, renewable 30-day sign-in, automatic background narration, three-second microphone inactivity cutoff and overlapping local transcription delivered. Verify hardware microphone recognition and perceived speech continuity with the user. Semester 2 advanced interaction remains separate.

Semester 1 follow-up quality. Removed mandatory hint loops and added workflow feedback, instruction handling and a calmer response to frustration. Repeated microphone timing passed simulated tests. Evaluate in-room noise, accent recognition and open-ended feedback quality separately.

Semester 1 integration pilot. Optional cloud help is wired into ordinary English conversation, including voice transcripts, with local fallback. Cloud responses arrive as a complete answer. Contextual cloud history and deployment are outside this milestone. Reserve 15 December for a demonstration rehearsal and corrections before 16 December submission.

Semester 1 integrated demo baseline. Local lesson, assessment, deduplication, saved progress and changed roadmap verified through disposable HTTP and MySQL integration. Added local speech detection during interruption, city weather, general cloud questions and interactive teaching visuals. Device audio acceptance, semantic retrieval, broader assessment validity and visual coverage are outstanding. See SEMESTER_1_DEMO.md. Semester 2 remains separate.

Semester 1 interface update. Online tutoring permission moved to Privacy & online services in Settings. Local remains the default.

### Semester 1 verification · 14 December 2026
Graph-assisted local document retrieval verified with a three-page PDF and Qwen2.5. Coverage depends on the curated topic map and text extraction.

### Semester 1 attachments · 14 December 2026
Guest uploads, multi-file switching and English image text extraction implemented. Screen understanding remains in Semester 2.

### Semester 1 · 14 December 2026
Added document follow-ups, local general fallback, repeated list detection and a 60/40 laptop workspace. Verify extraction on varied real syllabi.

### Semester 1 presentation Q&A
Implemented an interactive purple and gold voice dial with activity indicators and a separate temporary examiner conversation. Real room acoustics remain to be tested.

### Semester 1 release candidate · 14 December 2026
Ordinary chat replaces Presentation Mode. Voice and text accepted by Harsha. Added local semantic retrieval, per-file follow-ups, expandable concept diagrams, weakness-prioritized short-answer assessment, explicit knowledge gaps and 32 curriculum topics. Broader evaluation, difficulty adjustment and screen understanding remain outside this release.

### Semester 1 polish · 14 December 2026
Added local upload inspection, no-prompt actions and Java speech hints for English voices.

### Optional voice activation · 14 December 2026
Implemented foreground wake and shutdown phrases with local Vosk. Manual mic preserved. Check room noise and recognition distance on the demonstration laptop.

### Semester 1 · Evidence-based tutoring
Linked assessed prerequisite recall to local lesson selection, progress greetings and an interactive graph. Retain the distinction between term recall and demonstrated programming ability.

### Semester 1 usability · 14 December 2026
Drafting during generation and matching repeated page-labelled lines verified. Windows-to-Mac forwarding helper configured. Physical Mac browser and microphone tests pending.

Semester I voice verification remains open for two physical wake-to-question turns on the presentation laptop. The shared microphone path passed synthetic recording checks.

Semester I engagement check — review the relevance of closing questions across different subjects and follow-up turns.

Include wake-word interruption during active playback in the physical two-turn check.

Voice acceptance includes testing short technical questions with a physical microphone after the repeated transcript fix.

Verify hands-free timeout recovery under laptop CPU load while a real reply is streaming.

Check physical playback during hands-free shutdown and compare OCR text against real classroom screenshots.
