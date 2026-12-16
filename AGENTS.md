# ATHENA development rules

Jarvis assists Harsha with the MCA capstone. Read README.md, PROJECT_ROADMAP.md and DEVELOPMENT_LOG.md and inspect current files and Git status before editing. Preserve user changes, the presentation and demonstration prototype.

- Work on one milestone at a time. Test each feature, log evidence and unresolved issues, then advance. Keep the two semesters separate.
- Reuse working React and FastAPI components. Keep provider logic behind backend interfaces. Explain significant tradeoffs for the viva.
- Keep costs low. Ask before adopting paid services or major architectural changes. LLM and voice providers remain open.
- Never present diagnostics, fixtures or preview samples as model answers. Keep secrets out of client code, VITE_ variables, Git and logs.
- Preserve the minimal black, royal purple #54077B, gold #D69F11 and white interface. Avoid navy and cyan.
- Follow README verification instructions. Maintain this file, the README, roadmap and log with each relevant change.

- Keep automated browser tests silent. Mock speechSynthesis before the app loads and mute browser output. Never play real test audio through the user's speakers unless explicitly requested.

Keep English and Local as defaults during the hybrid trial. Show Local or Cloud in chat and document actual providers in the README. Mock cloud calls in automated tests and never send private test data to a provider.

Keep document requests local and session-bound. Test citations, no-match handling, removal and cross-session denial with synthetic material.

For narration changes, verify list order, stop behavior and citation preservation without playing real sound.

Report first question and follow-up timings separately for voice tuning. Distinguish backend WAV readiness from audible playback.

Test general document overview requests separately from topic-specific searches and unrelated questions.

Keep document practice distinct from model replies. Test grading, retries, source page and session isolation before changing assessment behavior.

Test quiz selection with distinct concepts, administrative noise, malformed model output, unsupported answers and duplicate prompts.

Keep mastery evidence server-side. Verify known BKT sequences, duplicate suppression and preservation across settings saves and separate accounts with disposable MySQL.

Keep concept names opt-in. Preserve settings and progress on profile edits. Verify label removal from history and never return internal evidence identifiers in account responses.

Verify graph cycles, missing prerequisites, order, different learner histories and unmapped fallback. Keep untested topics distinct from weak recall and respect opt-in concept labels.

Verify session restore and explicit logout using disposable MySQL. Never log session tokens or cookies. Test voice auto-send, resumed speech, Escape, silent timeouts and continued background playback with synthetic data and muted browser mocks.

Test follow-ups after an earlier tutor question with learner opinions, misconceptions, frustration and explicit task changes. Verify mic track shutdown separately from recognition completion on two consecutive turns.

Keep hybrid routing opt-in per chat. Only send the current message and tone with tutor instructions. Never send earlier exchanges or account fields. Verify local fallback, history-dependent references and reset behavior with mocks.

For Semester 1 acceptance, use SEMESTER_1_DEMO.md. Keep activity windows on loopback, verify interruption during speech, mock weather and cloud in automated tests, and label authored visual examples separately from live data.

Verify that online permission is managed in Settings, that Cancel discards changes and that chat has no cloud checkbox.

Verify graph-assisted retrieval with the synthetic study PDF. Check page order, missing evidence and unchanged original chunks. Keep document excerpts local.

Keep guest attachments isolated by a random session token. Verify multiple uploads, independent removal, local image OCR and chat preservation. Keep grading account-only.

Test repeated numbered lines across token boundaries, model release and source retention. Check other-module follow-ups per file and distinguish local general answers from cited excerpts.

Verify ordinary chat retains saved tone, interruption and context across two mic turns. Use a guest session for public tests. Verify semantic paraphrases, irrelevant queries and per-upload isolation.

Verify empty-composer file selection, one acknowledgment per batch and independent file switching. Check Java speech hints without changing the displayed text or JavaScript spelling.

Keep wake listening opt-in and temporary. Verify track release, stale callback suppression, manual control and shutdown using synthetic audio and muted browser tests.

For adaptive chat verify two disposable histories with the same request, opt-out, no untested-as-weak inference, no cloud calls for personalised lessons, progress greeting and graph navigation.

Test page-labelled duplicate paragraphs across token splits without dropping distinct numbers or fenced code. Check drafts survive completion and interruption. Keep second-device tests on loopback through an approved tunnel.

Keep the wake-to-question transition covered by silent tests for consecutive recordings on one worklet and track release on shutdown.

Check closing questions for duplicates, strict formats and incomplete answers. Distinguish authored Next step prompts from generated text.

Verify hands-free interruption during streaming and playback, stale greeting completion and draft protection.

Test repeated word and phrase recognition, recovery, rejection and normal repeated terms with synthetic input.

Simulate wake timeouts and recovery. Keep listener failure separate from explicit interruption.

Test microphone shutdown independently of reply playback. Check direct OCR reading, grounded explanation, session isolation and removal.
