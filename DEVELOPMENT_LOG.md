# ATHENA development log

## 2026-12-13 — V0.1 foundation verification

- Inspected the untracked starter before editing. No automated tests or dependency locks were present. No presentation or demonstration prototype edited.
- Verified Windows tools with Node 22.6.0, npm 10.8.2, Python 3.13.14 and Git 2.46.0.
- Installed backend dependencies in backend/.venv and recorded requirements.lock. FastAPI 0.168.0, Uvicorn 0.56.0 and Pydantic 2.14.4 passed pip check. React and React DOM 18.3.1 and Vite 6.4.6 installed with package-lock.json. npm reported zero vulnerabilities at installation.
- Corrected chat error handling so HTTP 422 and other server errors are distinguished from connection failures. Rebuilt successfully. The browser error display still needs an interactive check.
- Added four unittest cases using a temporary loopback Uvicorn server. All passed for health, diagnostic chat and preferences, invalid input and browser preflight.
- Started both servers on the documented ports. Headless browser rendered the React heading and online indicator. Health returned HTTP 200 with ai_connected false. Stopped test servers.
- Pending interactive acceptance checks are listed in README.md. No real LLM or voice provider selected. V0.2 is planned only.

### V0.1 preview troubleshooting

Removed forced en-IN playback when no matching speaker is available. Prefer installed English voices, honor explicit selection, resume paused speech and retry startup failure once. Added inline playback status. Three simulated browser tests and Vite build passed. Windows David, Hazel and Zira generated WAV streams in memory. Audible browser output remains unconfirmed.

### V0.1 voice selection and spoken diagnostics

First run now opens setup, including for legacy preferences. The browser saves the confirmed voice profile. Preview and diagnostic replies share the same speaker selection and rates (0.65, 1, 1.55). Neutral is approximate without a matching voice. A manual override clears on identity change. Four voice tests, four API tests and the build passed. Headless browser with simulated speech and API verified David slow preview and reply followed by Zira fast reply. Physical audio and perceived pace remain unverified.

## 2026-12-13 - V0.2 local trial

No configured hosted key or local model runner found. Trial choice is Qwen2.5 1.5B Instruct Q4_K_M via a replaceable llama.cpp CPU adapter inside the existing virtual environment. This uses laptop RAM and disk but avoids hosted credentials, remote inference and usage fees. Hosted benchmarking deferred until an approved provider is available.

### V0.2 verification

Verified the 1,117,320,736-byte GGUF against the publisher SHA-256. CPU wheel 0.3.38 raised Windows illegal instruction during initialization. Pinned working 0.3.18. Seven backend tests, four speech tests and Vite build passed. Simulated browser test confirmed history counts 0, 1, 0 around Clear conversation and preserved speaker changes. Real loopback API returned Tokyo then Japan for a contextual follow-up. Four requests took 2.71, 0.71, 1.73 and 1.88 seconds. Sarcastic tone was mild. No hosted prompts or inference charges. Peak memory and audible end-to-end quality remain unmeasured.

### V0.2 date and pace correction

Added local date lookup and refreshed model date context per request. Adjusted Medium to 1.25x and Fast to 1.6x. Eight API tests including year rollover, four simulated speech tests and Vite build passed.

### V0.2 streamed tutoring

Fixed delayed user-message display. Added optional HTTP streaming and queued speech, with input recovery after errors. Real stack lesson first text took 1.73 s and completion took 5.51 s. Follow-up took 1.44 s to first text and 3.54 s total. Earlier grading prompts incorrectly endorsed FIFO for a stack. Switched to guided hints and confirmed correct LIFO hint in final trial. Nine backend and seven frontend tests passed plus Vite build and simulated browser send, voice and clear checks. Physical audio onset unmeasured.

### Local microphone repair

Windows reported a healthy microphone array. Replaced browser network speech recognition with AudioWorklet capture and local Vosk 0.3.45 using the small English (India) 0.4 model. A temporary headless browser stayed in capture for four seconds and transcribed the synthetic capital of India question. The repeating fake audio source also produced the start of a second repetition. Physical microphone and accent accuracy remain unverified.

### Technical vocabulary accuracy

Compared two Windows synthetic voices on a Spring Boot ZIP instruction, a Java/MySQL question and a general question. Vosk garbled three of six clips. Whisper small.en with technical vocabulary hints preserved all six. Silence produced empty text. First clip took 5.62 s, subsequent clips 2.89–3.73 s with Qwen loaded. Verified the complete Spring Boot sentence through simulated browser Mic capture. Physical microphone and learner accent remain untested.

### Reading and visual explanations

Removed the 300 px internal scroll container and per-token scrollIntoView. Headless browser kept scrollY at 240 while simulated reply height increased by 2,008 px. Verified JDBC step selection and 45% / 100% bars at 360 px. Ten frontend and eleven API tests passed. Render topic diagrams above the text and inferred visuals below it to preserve reading position.

### Unexpected playback investigation

Earlier automated scroll tests submitted simulated messages without mocking speech output. This could explain unexpected audio. The exact source was not recorded. Added persistent mute, Escape, hidden-tab cancellation and automated-browser suppression. Automated browser checks now require both a muted browser and a simulated speech engine. Eleven frontend tests and production build passed.

### Mic inactivity timeout

Added a 10-second inactivity timer using sustained PCM energy, with noise suppression requested. Preserved manual stop, transcript review and the 30-second recording cap. Loud background noise may reset the timer.

### Spoken answer clarity

Added speech-only technical term expansion and formatting cleanup. Aligned stream offsets across leading whitespace and final trimming. Added regression tests for abbreviations, decimals and split technical names. All 17 frontend tests and build passed. Speaker pronunciation was not auditioned.

### V0.3 interruption controls

Added request cancellation and stale-response guards. Incomplete turns stay visible outside the six-turn model context. Production build and 17 frontend tests passed. Muted browser with simulated speech and denied microphone access verified cancellation, permission feedback and a subsequent typed turn. No physical recording.

### Interrupted generation and Spring pronunciation

Explicitly close response and provider iterators on disconnect. Wait up to six seconds for the model lock. Interrupted real Spring Boot generation after one chunk and completed the immediate follow-up in 0.47 seconds with lock released. Twelve API and eighteen frontend tests and build passed. Added speech-only Java and Spring pronunciation hints with 10% slower delivery for matching utterances. Audible quality remains unverified.

### V0.4 optional account integration

Installed MySQL Connector and Argon2 in the backend environment. Verified profile isolation, session revocation and clearing notes against disposable MySQL. Muted browser with simulated speech completed sign-up, save, logout and sign-in with a restored note. Twelve API regressions and production build passed. Existing MySQL80 service unchanged. Interactive administrator setup pending.

### Longer answers and speech preferences

Replaced phonetic Java substitution with native English spelling and added a preview. Added optional background narration. Silent browser checks passed for both visibility policies, mute and Escape. The test server logged a connection reset during browser teardown. Twelve API and eighteen frontend tests and build passed. Local detailed Spring Boot test reached 1,024 tokens and ended mid-step. The context remains 4,096 tokens. Long outputs can still require follow-ups.

### Answer continuation

Distinguished model length cutoffs from natural stops. Added automatic continuation and an optional Continue answer button. Verified real Spring Boot generation across a reduced 24-token test boundary and simulated split Java indentation in a muted browser. Earlier answers without finish metadata require a typed follow-up.

### Sign-in navigation

Returning accounts with saved preferences open chat with a username greeting. First-time setup remains available. Removed the temporary Test Java control. Production build and muted browser round trip with disposable MySQL passed, including learning note restoration.

### Spoken welcome

Greet signed-in users once when their selected voice is ready. Underscores become spaces in speech. Verified registration, returning sign-in and muted login with isolated MySQL and simulated speech.

### Language trial

Added opt-in Hindi and Marathi request languages and local multilingual Whisper small. Both synthetic voice transcripts had errors at two rates. Qwen produced incorrect capitals in initial testing. On a short retry only the Marathi answer was correct. No matching Windows voices found. Real speech and accented output unverified. Build, 13 API and 18 frontend tests passed.

### Hindi and Marathi speech output

Retained Qwen2.5 1.5B. Added offline eSpeak NG WAV fallback for missing browser voices. Local HTTP tests produced 35,937 Hindi and 44,071 Marathi samples. Physical speaker output and naturalness remain unverified.

### Hindi and Marathi tutoring failure

Reproduced forced English Hint / Try this after a previous quiz. Routed Hindi and Marathi outside English quiz templates and normalized Java and Spring Boot spellings. All 15 backend tests passed. Direct Qwen2.5 1.5B generated incorrect, repetitive responses about Japanese in both languages. The English control produced a relevant Spring Boot lesson. Native tutoring remains unreliable. No translation model installed.

### Offline NLLB translation experiment

Installed SentencePiece 0.2.3 and verified the offline model files. Six single-run paired prompts on the Windows CPU. Median direct time 7.25 s, translation pipeline 7.56 s. Both translated Spring Boot answers stayed on topic. Whole-paragraph translation dropped the Maharashtra capital fact. Retesting only the first sentence returned महाराष्ट्र राज्याची राजधानी मुंबई आहे. Both stack answers contradicted themselves before translation. No live rollout. M4 performance unmeasured.

### Live test-mode translation

Reproduced the Java/Japanese confusion through the FastAPI chat handler. Connected Hindi and Marathi test modes to offline NLLB with English Qwen generation and sentence-level output. Tested both prompts and the punctuated Hindi request after a quiz. All returned on-topic Spring Boot explanations. 17 backend tests and the production build passed. Native-speaker accuracy remains unverified.

### Voice Lab pilot

Verified pinned quantized ONNX models and generated four Kokoro samples, one Marathi MMS sample and two eSpeak NG baselines on CPU. One run per clip excluding model loading. Neural generation 2.53–3.56 seconds. All seven decoded in muted browser, favorites persisted in test storage and mute removed playback controls. English Whisper round trips matched. Hindi and Marathi had recognition errors, especially technical names. Human ratings pending. No live voice change. Vite build and 19 frontend tests passed.

### Live Voice Lab favorites

Mapped saved browser choices to live narration. Five neural voices produced non-silent WAV output on new sentences. Muted test browser with simulated speech, Web Audio and saved choices verified English, Hindi and Marathi IDs. 18 backend and 20 frontend tests passed. Production build passed. No real speaker playback. Cloud providers unchanged.

## 2026-12-13 English provider trial
Added opt-in personal Codex CLI tutoring and rule-based automatic routing with local fallback. Hid multilingual controls and retained experimental assets. A live standalone adapter check returned 42 for six times seven. All 20 backend and 20 frontend tests passed and Vite built successfully. API tests use mocks for scope, routing and failure behavior. Browser playback, teaching quality and end-to-end latency remain unverified.

English routing follow-up. Added local time and combined date/time queries, programming lesson routing and neutral Local/Cloud labels. Fixed a failed spoken time phrasing test. All 22 backend tests and 20 frontend tests passed. Production build passed and its JS scan found no configured provider names. Generated text and live browser behavior were not tested in this pass.

14 December 2026. Removed Response mode and retained local default. Added session-bound PDF and TXT retrieval with page excerpts. All 23 backend and 20 frontend tests passed. Vite build and pip check passed. Synthetic two-page API test with mocked account and model covered page 2, unsupported query, session isolation and removal. Real Qwen answered Nimbus from a synthetic TXT note. Live MySQL and browser workflow still need acceptance.

14 December 2026. Document replies now share the chat stream and retain citations. English voice preload, numbered headings, word boundaries and one-buffer lookahead added. 24 backend and 23 frontend tests passed and Vite built. Synthetic five-stage lesson with preloaded af_heart on Medium produced first heading at 1.93 s, WAV at 4.74 s and final text at 6.54 s in one backend run. Earlier full-point run took 8.60 s to first WAV. Timings vary. Silent checks cannot confirm audible pronunciation or gap-free playback.

14 December 2026. Baseline first WAV 4.21 s and repeated prompt 2.97/2.87 s. Two voice threads regressed to 6.95/4.12/4.10 s. Six voice threads, no idle spinning and three generation threads with six prompt threads yielded 4.17/2.08/1.93 s on the repeated workload. Final varied prompt run with preloaded voice produced WAV at 3.74/2.11/1.69 s. Follow-ups shared context and had different headings. First use still above target. No speaker test. Backend 24 and frontend 23 tests passed and production build succeeded.

December 14. Reproduced the concepts question returning no matches. Added overview routing and bounded sampling. All 25 backend tests passed including synthetic PDF access, removal, citations and no-match checks. Real local generation on synthetic Pandas excerpts identified Series, DataFrame and dropna. Inline page numbers were omitted by the model. Expandable excerpts retain page numbers. Original PDF not tested.

14 December 2026. Added document practice and server-side exact-term checks scoped to the current session. Passed 26 backend tests, 23 frontend tests and Vite production build. Synthetic PDF tests included citation, invalid index, removal and cross-session denial. Muted headless Chrome with mocked API and speech tested a 1/2 round followed by 1/1 on the missed question. Live MySQL browser workflow and question quality on actual study material remain unverified.

14 December 2026. Replaced position-based blanks with local concept questions and session caching. Initial synthetic Pandas trial returned only one usable item. Supplying target terms yielded five questions on DataFrame, groupby, dropna, merge and Pandas Series. Actual student PDF not available for evaluation. Passed 26 backend and 23 frontend tests, Vite build and a muted Chrome component test with mocked scoring and missed-only retry. Answer presence is checked, but semantic correctness and coverage remain uncertain.

14 December 2026. BKT pilot uses a locked profile update and hashed evidence for deduplication. Passed 28 backend tests, 23 frontend tests and production build. Disposable MySQL confirmed two-account isolation, logout, settings updates, duplicate suppression across sign-ins and new evidence. Initial strict equality comparison failed with a 2.78e-17 JSON round-trip difference and now uses absolute tolerance 1e-14. Muted Chrome with mocked scoring verified 15% and 69% displays, retry label and round score. Full live browser and database flow and model calibration remain unverified.

14 December 2026. Added authenticated learner summary and goal settings. Verified 29 backend tests, 23 frontend tests, production build and disposable MySQL isolation, preference preservation, history and label removal. Muted headless Chrome with mocked account calls passed empty state, goal save, opt-in, quiz revision refresh and history checks. Full live browser plus MySQL workflow remains unverified. Old evidence hashes cannot reconstruct names or historical timestamps.

14 December 2026. Added NetworkX 3.7 and a local learning roadmap in the learner profile. Verified graph validation, prerequisite order, changed evidence, unsupported goals and SQL versus Pandas GroupBy. Passed 34 backend tests, 23 frontend tests, production build, pip check and disposable MySQL isolation. Muted Chrome used a real generated GroupBy plan with simulated account responses and confirmed topic selection and next-step refresh. Full browser plus live database flow remains unverified.

14 December 2026. Removed lab and tab checkbox from live settings. Added regular English neural choices, silent sign-in restoration and account header. Disposable MySQL and HTTP cookie checks passed renewal, sign-out and preference restoration using existing session grants. Mic sends fresh commands after three seconds of silence. Local recognition begins during the quiet tail. Resumed input supersedes the provisional result. Added bounded silence compression and early long-clause playback. On two synthetic English clips the previous decoder took 3.62 and 3.37 s, greedy took 3.25 and 2.96 s after a separate 1.82 s model load. Generated punctuation samples lost 0.58 and 0.54 s of near-silence and retained words in transcription. These are component timings, not user-to-speaker latency. 36 backend and 28 frontend checks, Vite build and muted Chrome with simulated session, mic, background playback, Escape and logout passed. Real listening and microphone accuracy remain unverified.

14 December 2026. Reproduced the mandatory Hint and Try this template after a tutor question. Removed forced templates and differentiated workflow feedback from factual claims. Local Spring Boot replay addressed download and extraction. A misconception trial showed contradictory praise before prompt tuning. Natural emotional responses and factual accuracy remain variable. Final muted Chrome mock with deliberate recognition delay measured 3000 ms from last simulated speech to track stop on each of two turns, one submission each. Neither local prerecorded English clip timed out early. All 39 backend tests and 31 frontend tests passed, and the production build succeeded. No physical microphone or speaker validation.

14 December 2026. Enabled current-question-only hybrid opt-in. Prior turns remain local. Corrected a false local route for a self-contained statement followed by Is that correct. Passed 41 backend and 31 frontend tests, Vite production build and muted Chrome with mocked account and cloud responses for local default, opt-in and clear. Mocked cloud outage streamed the local fallback. Separate manual Codex adapter trial on a synthetic ZIP question returned extraction and IDE guidance in 7.09 seconds. Live end-to-end voice latency and full Semester 1 acceptance remain unverified.

14 December 2026. Semester 1 integration. Silero recognized prerecorded speech and rejected silence. Muted Chrome interruption with noisy synthetic input and mocked activity detection stopped both tracks about 3.00 s after speech. Live Pune geocoding and forecast succeeded on retry after an initial failure. Manual synthetic cloud exam-stress prompt returned supportive feedback in 9.57 s. Muted Chrome verified city entry and interactive GroupBy, plot and Spring Boot steps. Disposable MySQL plus real local Qwen and FastAPI exercised two TXT uploads, a cited lesson, quiz, retry protection, a changed DataFrame roadmap state and progress after login. Passed 47 backend and 33 frontend tests, pip check and production build. Actual acoustic echo and user-perceived latency remain unverified.

Removed the cloud checkbox from chat. Verified active ChatGPT login, production build, 33 frontend tests and muted Chrome using mocked replies for default, cancel, save and clear. No live prompts sent in this UI check.

### 14 December 2026 · Graph-assisted document questions
Linked local retrieval to curriculum prerequisites and labeled source excerpts. The disposable MySQL semester check with real Qwen2.5 returned CampusCode on page 3 with sources 3, 2, 1. Unrelated search, quiz deduplication, roadmap changes and restored progress passed. Backend 49 tests and frontend 33 tests passed. Vite built successfully. Cloud generation and browser rendering were not exercised in this check.

### 14 December 2026 · Composer uploads
Added guest sessions, separate file handles, attachment selection, microphone icons and browser English OCR. Removed the privacy panel and retained explicit cloud opt-in. Backend 49 and frontend 33 tests passed. Production build and muted Chrome with mocked HTTP passed a two-TXT and generated PNG upload, OCR, file selection, removal and history check after fixing the English data filename.

### 14 December 2026 · Follow-ups and chat layout
Verified synthetic numbered module retrieval and duplicate suppression before narration, generator release and zero-source fallback. Backend 53 and frontend 33 tests passed. Vite built. Muted Chrome with mocked HTTP measured 841.8 and 561.2 CSS pixels without horizontal overflow. Original Java Programs PDF unavailable.

### 14 December 2026 · Presentation Q&A
Frontend 33 and backend 54 tests passed. Production build passed. Muted Chrome with synthetic microphone input and mocked transcription verified the examiner request and original chat restoration. Local model initially overstated difficulty adjustment. After narrowing project context the retest identified BKT and roadmap recommendations correctly. Four conversation tests passed after final tuning. No live microphone, listening or cloud evaluation.

### 14 December 2026 · Semester 1 release candidate
Removed Presentation Mode. Harsha reported working voice and text. Verified 57 backend and 34 frontend tests, pip check, Vite production build and muted Chrome with two simulated turns, saved tone, ordinary context, OCR, 60/40 layout and a generated concept diagram. Real MiniLM found paraphrases and rejected unrelated material. Disposable MySQL and FastAPI with local Qwen verified citations, gap detection, weak Stack prioritized in a fresh quiz, duplicate suppression, roadmap updates and persistence. Cloud services mocked. No live classroom audio, original Java PDF or accuracy benchmark.

### 14 December 2026 · File-only uploads and Java speech
58 backend and 35 frontend tests passed. Production build and muted Chrome with mocked HTTP verified an empty file prompt, Summarize, batch handling and removal after fixing the action placement. Offline Whisper recognized Java and Java Spring Boot in both local English voices at Medium. Browser pronunciation was checked at the utterance level only. No audible evaluation.

### 14 December 2026 · Hands-free listening
59 backend and 37 frontend tests passed. Vite built. Both local English voices triggered wake and shutdown on synthetic speech. Two unrelated phrases per voice were ignored. Muted Chrome with mocked media and HTTP verified greeting, question submission, both tracks stopped and no later wake requests. Live acoustic acceptance pending.

### 14 December 2026 · Explainable personalised lessons
62 backend and 38 frontend tests passed. Vite built. Muted Chrome verified a synthetic welcome, graph edges, topic selection and the evidence disclosure. The disposable MySQL integration used two accounts with identical GroupBy requests. DataFrame evidence yielded 15% and 92% recall with different activities. Early model output confused sorting with grouping and shape with group sizes. After a final curriculum guidance adjustment a direct local model replay with the same histories used df.shape for dimensions and groupby(...).size() for counts. These are synthetic observations, not accuracy or learning gains. No real user profile or cloud generation used.

### 14 December 2026 · Document loops, drafts and performance
64 backend and 38 frontend tests passed. Vite built. Muted Chrome verified a draft during a long mock stream, no second submission, completion and interruption. Silent check_latency.py first and follow-up WAV readiness in seconds was 5.12, 2.16, 2.06 before and 5.98, 1.97, 1.52 after. Revised first heading times were 4.24, 0.47, 0.37. Text completion was 7.30, 1.74, 1.81. Playback was not measured. SSH -G verified two forwarded ports offline. Revised report copies rendered to 28 pages with all contents entries checked.

### 2026-12-16 — Hands-free question capture
Removed the delayed speaking-state check after the greeting. Reused the standby worklet for question audio. Node ran 39 passing frontend tests and Vite built successfully. Synthetic frames and mocked transcription verified two recordings, silence and track release. Physical microphone and audible response latency remain unverified.

### 2026-12-16 — Follow-up questions
65 backend and 40 frontend tests passed. Vite built successfully. A local GroupBy answer omitted its requested question, so the UI now supplies a labelled, authored prompt when needed. Physical playback and live cloud behaviour were not tested.

2026-12-16 - Wake commands can cancel streaming and narration. Added turn and greeting guards. 42 frontend tests passed and Vite built. Physical echo and wake detection during playback remain unverified.

2026-12-16 - Removed fixed Whisper hints, retried looped English transcripts once and rejected persistent loops before chat submission. 67 backend tests passed. Heart and Michael synthetic audio both transcribed as Explain spring boot. Physical input remains unverified.

2026-12-16 - Wake checks drop individual timeouts and disable listening after three consecutive timeouts while preserving pending answers. Simulated delays and recovery passed in the 42-test frontend suite. Vite build passed. Real laptop latency was not measured.

2026-12-16 - Separated hands-free shutdown from response cancellation. Preserved image OCR text per upload and routed transcription and explanation requests separately. 67 backend tests and 43 frontend tests passed, plus Vite build. Tests supplied synthetic extracted text. Actual DebugPress.png and physical playback were not verified.
