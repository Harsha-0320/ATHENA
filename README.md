# ATHENA — An Intelligent Adaptive AI Assistant for Personalized Learning and Skill Development

V0.2 runs Qwen2.5 1.5B Instruct Q4_K_M locally through FastAPI and llama.cpp. No API key is required. Check important answers independently. React keeps chat in memory and saves preferences in browser localStorage. Microphone input is transcribed locally with faster-whisper. Browser speech output may still use a remote voice.

## Start on the prepared laptop

Open two PowerShell terminals in the ATHENA project root. In the first run

```powershell
.\backend\.venv\Scripts\python.exe -m uvicorn main:app --app-dir backend --reload --reload-dir backend
```

In the second run

```powershell
npm.cmd --prefix frontend run dev -- --strictPort
```

Open http://localhost:5173 in Chrome or Edge. API docs are at http://127.0.0.1:8000/docs. Stop each server with Ctrl+C. Keep these ports because the frontend API address and allowed browser origins depend on them.

## Fresh Windows setup

Tested with Python 3.13.14, Node 22.6.0 and npm 10.8.2. Run once from the project root before starting on a fresh checkout.

```powershell
python -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install --only-binary=:all: --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu -r backend\requirements.lock
.\backend\.venv\Scripts\python.exe backend\setup_model.py
.\backend\.venv\Scripts\python.exe backend\setup_speech.py
npm.cmd --prefix frontend ci
```

backend/requirements.txt defines the allowed dependency ranges. The lock snapshot records tested versions.

## Repeatable checks

```powershell
.\backend\.venv\Scripts\python.exe -m pip check
.\backend\.venv\Scripts\python.exe -m unittest discover -s backend -v
npm.cmd --prefix frontend run build
```

## Interactive V0.2 checks

- Confirm Local AI ready. Ask for the capital of Japan and then which country that city is in. Clear conversation and verify the thread disappears. Try 12,001 characters and confirm a validation message.
- Change tone and pace, play audio before saving and test Stop. Choose Male, Female or Neutral and Slow, Medium or Fast, then select Start with ATHENA. Settings lets you change or cancel edits. Automatic selection uses known speaker names, with pitch approximation when needed. Neutral may use Hazel at natural pitch. Manual speakers override automatic selection until identity changes. Replies are spoken automatically using browser speech synthesis. Remote voices may send text to a speech service.
- Save and reload in the same browser and origin. Verify all selections persist.
- Allow the microphone, dictate a short phrase and verify the transcript waits for Send. Check typing still works if permission is denied.
- Stop FastAPI and check the offline indicator after the next five-second poll. Restart and verify recovery.

See [roadmap and V0.2 plan](PROJECT_ROADMAP.md), [verification history](DEVELOPMENT_LOG.md) and [development rules](AGENTS.md).

### Voice preview troubleshooting

Click Play preview before saving. If the status says Playing or Preview finished but audio is silent, check the tab mute setting, Windows volume mixer and output device. Try an installed local voice such as Microsoft Zira if listed. A failed startup retries once unless playback is blocked. Run `node --test frontend/src/preview.test.js` for simulated playback tests.

## Local inference

Restart any V0.1 backend after upgrading. The setup script verifies the existing file or downloads about 1.1 GB from the Qwen publisher on a fresh machine. Keep the Windows CPU wheel pinned to 0.3.18. Run these commands from the project root for additional checks.

```powershell
node --test frontend/src/preview.test.js
.\backend\.venv\Scripts\python.exe backend\check_local.py
```

The latter starts a temporary loopback API and runs four real prompts. Stop other model instances first to conserve RAM. React sends up to six completed exchanges. The server drops older pairs to fit 4,096 tokens and allows up to 1,024 generated tokens depending on prompt length. Clear conversation or reload to reset browser context. One generation runs at a time. The browser times out after five minutes and retains failed input. A timed-out computation may continue locally.

Optional PowerShell environment variables apply before server startup. ATHENA_MODEL accepts a compatible Qwen ChatML GGUF path. ATHENA_PROVIDER set to diagnostic explicitly disables inference for connection tests. A missing model in local mode returns 503. Browser voice services may process transcripts or spoken answers remotely.

Direct local date questions use the backend computer clock and display a local clock label. The model receives the current local date on every chat request. Speech preview and replies use Slow 0.65x, Medium 1.25x and Fast 1.6x.

### Streamed tutoring

Try "Teach me how a stack works" and respond to the practice question. ATHENA prompts the model for a concept, example and question, then guides practice with hints. Feedback is experimental and unsuitable for grading. Send shows the question immediately. The UI requests newline-delimited JSON over POST /api/chat with stream=true, speaks completed sentences, and saves only complete turns in chat context. Omit stream for a single JSON reply. Run node --test frontend/src/preview.test.js frontend/src/reply.test.js to check speech and streaming.

### Microphone input

Open localhost in Chrome or Edge. Press Mic, allow access, wait for Listening locally and speak in English. Select Stop mic when finished. Recording stops after 30 seconds at most. Review the editable transcript and press Send. The browser sends 16 kHz mono PCM only to local FastAPI. Audio is processed in memory. The first transcription loads Whisper small.en (about 486 MB on disk). The CPU runs INT8 inference with software vocabulary hints. The older Vosk model is used only if already installed and Whisper weights are absent. Restart FastAPI after changing models. If access is denied, check site and Windows microphone permissions.

### Reading answers and exploring visuals

Scroll the page freely during generation. Jump to latest returns to the conversation end. Try “Explain Spring JdbcTemplate”, “Teach me stacks using a stack”, “Explain a queue”, “Explain time complexity” or “Chart: Java 4.5 ms, Python 10 ms”. Topic examples use interactive teaching components. Process diagrams can use a short arrow-separated chain such as Client -> API -> Database. Charts require 2–10 nonnegative values with matching units. Model-provided values and steps need independent verification. Include “text only” to skip visuals.

### Speech controls

Press Escape to stop the current narration, including pending sentences. Mute ATHENA disables spoken replies and previews until you unmute. The browser saves this preference when storage is available. By default hiding the tab stops narration and returning does not replay it. Microphone capture is separate.

Mic shuts off after 10 seconds without detected voice activity, or 30 seconds total. Sustained sound resets the silence timer. An entirely silent timeout skips transcription. Earlier speech remains available for review before sending.

Spoken answers use frontend/src/pronunciation.js for technical names and sentence boundaries. This changes only the speech input. Browser voices vary in pronunciation. Run node --test frontend/src/reply.test.js to verify the silent narration checks.

### Interrupting a reply

During generation, Stop reply cancels the response and its narration. Mic does the same and requests a new recording. The partial reply stays visible with an interrupted label and is excluded from future model context. If microphone permission is denied, type instead. Escape stops speech while text continues.

After interruption the backend allows up to six seconds for the model to become available. Java and Spring Boot narration uses pronunciation hints and a 10% reduction from the selected pace for matching utterances.

## V0.4 optional local accounts

Guest mode works without database setup. For MySQL 8 on 127.0.0.1 port 3306 run once from the project root in an interactive PowerShell terminal.

```powershell
.\backend\.venv\Scripts\python.exe backend\setup_accounts.py
```

Enter the MySQL administrator name (Enter for root) and password locally. The setup creates a new athena database and athena_app user. Use only on a server where these names are unused. MySQL schema creation is not transactional. Inspect any partial setup before retrying. The generated application credential lives in backend/.env.mysql in plaintext. Keep this ignored file private. The admin password is not stored.

Restart FastAPI and open Settings. Choose a username of 3–32 letters, digits or underscores and a password of 10–128 characters. Create account, choose voice settings, optionally enter a learning note and save. The note accompanies future answers. Clear note then save to remove it. Sign out clears the active conversation. Chat transcripts are not saved to MySQL. Browser refresh requires signing in again. Sessions expire server-side after eight hours. Local development only. Keep FastAPI bound to loopback.

Run backend/check_accounts.py with the project interpreter to test two accounts on a disposable server with mysqld on PATH.

Returning users with saved preferences enter chat immediately after sign-in. Use Settings to change the learning note and preview the selected voice. Keep speaking when I switch tabs is optional and stored per browser. Use “in detail” or “step by step” for longer lessons. If an answer reaches the limit, ask to continue from the last completed step.

### Long answers

The local model generates up to 1,024 tokens per section. A length cutoff triggers a second section automatically. If both sections reach the cap, select Continue answer on the latest reply. New text appends to that message and only the new portion is narrated. The 4,096-token context may require dropping old turns or the beginning of a long answer. Check generated code for consistency across sections.

### Hindi and Marathi trials

Choose Conversation language in chat. Review the transcript before Send. Replies prefer a matching local browser voice. If none is installed, FastAPI uses eSpeak NG offline. It supports three speeds with one synthetic voice per language. Restart FastAPI after upgrading. These experiments have produced wrong facts and transcription errors. English remains the default. Fresh installs can add the multilingual model with the backend virtual environment Python and backend/setup_speech.py --multilingual. The optional silent backend/check_indic.py test requires espeakng-loader==0.2.4.

### Offline translation pilot (research only)

Run from the project root with the existing backend environment. Install the optional backend/requirements-trial.txt with pip, run backend/setup_translation_trial.py and then backend/translation_trial.py using that interpreter. The setup verifies a pinned third-party CTranslate2 INT8 conversion from JustFrederik/nllb-200-distilled-600M-ct2-int8. See https://huggingface.co/facebook/nllb-200-distilled-600M for the noncommercial research terms. The pilot overwrites backend/translation_results.json with six synthetic examples. It does not modify live chat. Each generation is capped at 128 tokens. Times exclude startup, model loading and speech.

### Experimental chat translation

Hindi and Marathi test selections now use the local NLLB research bridge. On a fresh install, install backend/requirements-trial.txt and run backend/setup_translation_trial.py with the backend interpreter before selecting these modes. Restart FastAPI and refresh the browser. English is unchanged. New explicit lessons start fresh. Other translated requests include at most two previous exchanges. Fenced code is preserved in outgoing translations. Continuation involves translating the answer back to English and may lose detail. This is a noncommercial experiment only.

### Voice Lab

Settings → Open Voice Lab. Select a language and press Play on individual clips. Listen for natural pauses, pronunciation of Harsha and Spring Boot, and the final words. Favorite selects the live voice for that language in this browser. Unstar to restore default playback. English favorites also handle welcome and preview. The model files must be installed on the backend. Escape or mute stops playback. Samples are prerecorded and exclude model loading time. Live replies synthesize new WAV audio in memory. Neural voices use their own pace scaling. Marathi MMS switches to Kokoro Heart for Latin terms. No chat data is used.

To rebuild, run backend/setup_voice_lab.py followed by backend/build_voice_lab.py with the backend virtual environment. This uses ONNX Runtime and eSpeak NG from the installed dependencies. Models are stored under ignored backend/models/voice-lab. The generated WAV clips and clips.json live in frontend/public/voice-lab. Source models are https://huggingface.co/hexgrad/Kokoro-82M and https://huggingface.co/facebook/mms-tts-mar (CC BY-NC 4.0 for MMS, noncommercial use only). Conversion revisions are pinned in setup_voice_lab.py.

## English hybrid trial (personal localhost only)

Restart FastAPI and refresh the frontend. The chat interface uses Local (Qwen2.5). Cloud and Automatic remain backend-only experiments. English is the only chat and Voice Lab choice. Earlier multilingual instructions apply to archived experiments.

Cloud uses the installed Codex CLI signed in through ChatGPT. Check with codex login status. Each new question runs in a temporary directory with a read-only sandbox and a 90 second generation timeout. Only the current question, teaching instructions and tone go into the prompt. No profile or prior turns are included. Ask self-contained questions. Answers arrive together before narration. Stopping in the browser may leave the CLI running until completion or timeout.

Automatic tries Cloud for questions over 350 characters or recognized programming lesson requests or prompts matching selected keywords such as compare, debug and step by step. It falls back to Local on CLI failure. Recognized local date and time requests use the laptop clock. Continuations stay local. Answers show Local or Cloud without vendor names. Generated answer text is unfiltered. Do not submit sensitive data. Cloud uses the host's account allowance. Keep FastAPI bound to 127.0.0.1 because the chat route has no account access check. Do not deploy this personal trial.

## V0.5 document demo

Install backend requirements including pypdf 7.3.1, restart FastAPI and refresh Vite. Sign in through Settings and save your voice choice. Upload one trusted text PDF (80 pages maximum) or UTF-8 TXT under 5 MiB. Upload and removal clear the chat. Ask a self-contained question using terms in the text. Expand Source to check physical PDF page numbers and original passages. TXT is page 1. Remove and clear chat returns to general questions.

The server keeps up to 12 session documents in RAM. Sign-out, removal, replacement, eviction or restart discards them. Refresh loses the attachment handle. Avoid sensitive files. No OCR. Up to 500 overlapping chunks of 120 words each are scored by inverse document frequency of matching terms. Specific questions use up to three ranked excerpts. For an overview, ask "Tell me what concepts are in the PDF". ATHENA samples up to eight excerpts across the document (3,200 characters total). Expand sources to check pages. Topics outside the sample may be missed. Keyword matches can be irrelevant and generated citations can be wrong. Verify against the expandable sources.

### Document narration
Restart FastAPI and refresh the frontend together. With an English neural favorite and sound enabled, attaching a document starts loading the shared voice model silently. Answers stream into chat, followed by page excerpts. The player prepares one segment ahead. CPU load can still cause pauses. Stop audio cancels queued playback. Stop reply also interrupts generation.

### Silent latency check
With FastAPI stopped to avoid competing model instances, run backend\.venv\Scripts\python.exe backend\check_latency.py from the project root. This uses synthetic notes, preloaded af_heart at Medium and three prompts. The heading, WAV and complete columns measure elapsed seconds from each question to first heading, first generated audio and finished text. Browser and speaker delays are excluded. Different generated headings can change timings. Qwen uses six prompt threads and three generation threads so Kokoro can synthesize concurrently with six threads and idle without spinning.

### Document concept quiz
After signing in and attaching an English document, select Quiz me. The local model writes up to five questions from ranked passages. Definitions, operations, repeated terms and coverage across pages influence selection. ATHENA checks for an answer in the cited passage, filters repeated questions and can derive questions from explicit definitions when generation falls short. This cannot guarantee factual correctness or exam relevance.

Enter a short term or method name. Case, surrounding punctuation, leading English articles and empty function parentheses are ignored. General synonyms and free-form explanations are not graded semantically. Feedback shows the original passage and page. Retry missed questions scores a new round. Questions are cached until the attachment is discarded. Ending a quiz clears the round. The score measures exact recall and is not a saved mastery estimate.

### Bayesian Knowledge Tracing pilot
After checking an answer, view Estimated recall. Expand Recall estimates at the end of a round for lowest-first results with page references. The round score resets on retry. Estimates persist per signed-in account. Only the first response per normalized answer term and normalized source passage counts. A differently worded excerpt for the same term supplies new evidence. Repeated practice still gets feedback.

Each term starts at 30%. With assumed guess 20%, slip 10% and learning 10%, multiply the prior and its complement by their response likelihoods, normalize to obtain the posterior, then add 10% of the remaining unknown probability. The first correct response gives about 69%, an incorrect one about 15%. These are illustrative parameters without calibration or forgetting. Exact term recall is a proxy for a skill. Ambiguous terms may combine unrelated contexts and wording changes may split a skill.

The server keeps a private _bkt field in the existing MySQL preferences JSON, excluded from login responses. It contains per-account hashed term and passage identifiers and probabilities. The profile does not save source passages, submitted answers or question prompts. Optional concept names can contain terms from your document. Removing a document does not erase the account estimates. No schema migration is needed. From backend, run the virtual environment Python on check_accounts.py with mysqld on PATH to verify persistence on a disposable instance.

### Basic learner Digital Twin
Sign in, finish voice setup and open My learning profile above document upload. Save a learning goal and optionally enable Remember quiz terms before answering. The local roadmap matches your goal to curriculum topics. It is not sent to a cloud service. Existing concepts start with numbers because earlier hashes cannot recover their names. Answering again with the setting enabled can label them without counting the same evidence twice. Turning it off and saving removes labels, including from displayed history. Removing a document leaves your profile intact.

After answering, check the numbered concept in quiz feedback and the updated profile. Review first means below 50% estimated recall. Stronger recall requires at least 80% and two distinct passages. Remaining concepts appear under Keep practising. These are provisional display thresholds. The ten most recent counted answers since this update include timestamps and correctness. Earlier attempts still contribute to totals. The account JSON holds the goal, history, settings and estimates. No schema migration is required.

### Semester 1 learning roadmap
Install the updated backend requirements (NetworkX 3.7) and restart FastAPI. Open My learning profile, save Learn GroupBy or Learn JdbcTemplate and select each topic to inspect its task and immediate prerequisites. The numbers give one valid study order. The next task skips topics with stronger recall. Without remembered names, goal-based steps may be untested even when numbered quiz results exist.

NetworkX checks a curated directed acyclic graph of 20 topics across Pandas, SQL and Java/Spring Boot. An edge points from prerequisite to dependent. The planner uses ancestors and topological sorting, preferring lower recall among available topics. Topic aliases use the lowest matching estimate. A broad track goal favors its lowest estimated non-strong topic or a default destination. Without a mapped goal, the lowest non-strong result is used when available. An unmapped result gets a review suggestion only. This graph is not automatically extracted from PDFs. Tasks are authored practice suggestions. No cloud requests or automatic assessment of task completion.
