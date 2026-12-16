# ATHENA — An Intelligent Adaptive AI Assistant for Personalized Learning and Skill Development

See [Semester 1 demonstration and verification](SEMESTER_1_DEMO.md).

The Semester 1 build runs Qwen2.5 1.5B Instruct Q4_K_M locally through FastAPI and llama.cpp. No API key is required. Check important answers independently. React keeps chat in memory and saves guest preferences in localStorage and account preferences in MySQL. Microphone input is transcribed locally with faster-whisper. Browser speech output may still use a remote voice.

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
- Change tone and pace, play audio before saving and test Stop. Choose Male, Female or Neutral and Slow, Medium or Fast, then select Start with ATHENA. Settings lets you change or cancel edits. Automatic selection uses known speaker names, with pitch approximation when needed. Neutral may use Hazel at natural pitch. Manual speakers override automatic selection until identity changes. Replies use the saved browser or local neural voice. Remote voices may send text to a speech service.
- Save and reload in the same browser and origin. Verify all selections persist.
- Allow the microphone, dictate a short phrase and verify a fresh voice command sends after silence and an existing typed draft waits for Send. Check typing still works if permission is denied.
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

Open localhost in Chrome or Edge. Press Mic, allow access, wait for Listening locally and speak in English. Select Stop mic to finish early. Recording stops after 30 seconds at most. A command started with an empty message sends automatically in the visible tab. With a draft or hidden tab, review and press Send. Escape cancels the pending command. The browser sends 16 kHz mono PCM only to local FastAPI. Audio is processed in memory. Opening the mic starts loading Whisper small.en (about 486 MB on disk). The CPU runs INT8 inference without a fixed vocabulary prompt. English Whisper retries once with a wider search if a sequence of up to 12 words repeats four times consecutively. Persistent loops are rejected before chat submission. The older Vosk model is used only if already installed and Whisper weights are absent. Restart FastAPI after changing models. If access is denied, check site and Windows microphone permissions.

### Reading answers and exploring visuals

Scroll the page freely during generation. Jump to latest returns to the conversation end. Try “Explain Spring JdbcTemplate”, “Teach me stacks using a stack”, “Explain a queue”, “Explain time complexity” or “Chart: Java 4.5 ms, Python 10 ms”. Topic examples use interactive teaching components. Process diagrams can use a short arrow-separated chain such as Client -> API -> Database. Charts require 2–10 nonnegative values with matching units. Model-provided values and steps need independent verification. Include “text only” to skip visuals.

### Speech controls

Press Escape to stop the current narration, including pending sentences. Mute ATHENA disables spoken replies and previews until you unmute. The browser saves this preference when storage is available. By default hiding the tab stops narration and returning does not replay it. Microphone capture is separate.

Mic shuts off after 3 seconds without detected voice activity, or 30 seconds total. Sustained sound resets the silence timer. An entirely silent timeout skips transcription. Recognition can start after 800 ms of quiet. If speech resumes, ATHENA waits for a new decode of the complete recording. Only the final transcript can be sent. English uses greedy decoding for speed. Test names and technical terms on the intended microphone.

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

Restart FastAPI and open Settings. Choose a username of 3–32 letters, digits or underscores and a password of 10–128 characters. Create account, choose voice settings, optionally enter a learning note and save. The note accompanies future answers. Clear note then save to remove it. Sign out clears the active conversation. Chat transcripts are not saved to MySQL. Sign in once after upgrading. A persistent HttpOnly, SameSite Strict cookie restores the account silently and renews its 30-day lifetime on successful app startup. Use the same browser profile and hostname. Cookies for localhost and 127.0.0.1 are separate. Sign out on shared devices. Clearing cookies, expiration and private browsing can require signing in again. Reopening restores settings, not chat history or document handles. Local development only. Keep FastAPI bound to loopback.

Run backend/check_accounts.py with the project interpreter to test two accounts on a disposable server with mysqld on PATH.

Returning users with saved preferences enter chat immediately after sign-in. Use Settings to change the learning note and preview the selected voice. Switching tabs keeps active speech playing by default, subject to browser audio policies. Closing the page stops it. Use Escape, Stop audio or Mute to stop playback. Use “in detail” or “step by step” for longer lessons. If an answer reaches the limit, ask to continue from the last completed step.

### Long answers

The local model generates up to 1,024 tokens per section. A length cutoff triggers a second section automatically. If both sections reach the cap, select Continue answer on the latest reply. New text appends to that message and only the new portion is narrated. The 4,096-token context may require dropping old turns or the beginning of a long answer. Check generated code for consistency across sections.

### Hindi and Marathi trials

Choose Conversation language in chat. Review the transcript before Send. Replies prefer a matching local browser voice. If none is installed, FastAPI uses eSpeak NG offline. It supports three speeds with one synthetic voice per language. Restart FastAPI after upgrading. These experiments have produced wrong facts and transcription errors. English remains the default. Fresh installs can add the multilingual model with the backend virtual environment Python and backend/setup_speech.py --multilingual. The optional silent backend/check_indic.py test requires espeakng-loader==0.2.4.

### Offline translation pilot (research only)

Run from the project root with the existing backend environment. Install the optional backend/requirements-trial.txt with pip, run backend/setup_translation_trial.py and then backend/translation_trial.py using that interpreter. The setup verifies a pinned third-party CTranslate2 INT8 conversion from JustFrederik/nllb-200-distilled-600M-ct2-int8. See https://huggingface.co/facebook/nllb-200-distilled-600M for the noncommercial research terms. The pilot overwrites backend/translation_results.json with six synthetic examples. It does not modify live chat. Each generation is capped at 128 tokens. Times exclude startup, model loading and speech.

### Experimental chat translation

Hindi and Marathi test selections now use the local NLLB research bridge. On a fresh install, install backend/requirements-trial.txt and run backend/setup_translation_trial.py with the backend interpreter before selecting these modes. Restart FastAPI and refresh the browser. English is unchanged. New explicit lessons start fresh. Other translated requests include at most two previous exchanges. Fenced code is preserved in outgoing translations. Continuation involves translating the answer back to English and may lose detail. This is a noncommercial experiment only.

### English voice selection

Voice Lab is a development experiment and no longer appears in Settings. Choose Male or Female, then select ATHENA · Natural under English voice to use the installed local neural model. Automatic uses an available browser voice. Neutral uses the browser. Preview and save while signed in. Old browser-wide lab stars are no longer applied across user accounts. Existing saved browser selections remain in place. Live speech is generated in memory. Neural pacing uses model-specific rates. Escape or mute stops playback.

To rebuild, run backend/setup_voice_lab.py followed by backend/build_voice_lab.py with the backend virtual environment. This uses ONNX Runtime and eSpeak NG from the installed dependencies. Models are stored under ignored backend/models/voice-lab. The generated WAV clips and clips.json live in frontend/public/voice-lab. Source models are https://huggingface.co/hexgrad/Kokoro-82M and https://huggingface.co/facebook/mms-tts-mar (CC BY-NC 4.0 for MMS, noncommercial use only). Conversion revisions are pinned in setup_voice_lab.py.

## English hybrid trial (personal localhost only)

Restart FastAPI and refresh the frontend. The chat starts on Local (Qwen2.5). Open Settings → Enable ChatGPT, then Save and return to enable automatic routing for the current chat. Clear conversation, reload, switch account or attach a document to return to Local. A document uses its own local endpoint. Typed messages and microphone transcripts use the same consent setting. Chat and speaker settings use English. Earlier multilingual instructions apply to archived experiments.

Cloud uses the installed Codex CLI signed in through ChatGPT. Check with codex login status. Each new question runs in a temporary directory with a read-only sandbox and a 25 second generation timeout plus a separate sign-in check. Only the current question, teaching instructions and tone go into the prompt. No profile or prior turns are included. Ask self-contained questions. Answers arrive together before narration. Stopping in the browser may leave the CLI running until completion or timeout.

Automatic uses keyword and length rules to select self-contained lessons, explanations and proposed solutions for Cloud. Greetings and recognized references to previous turns stay local. Include the relevant details in the current question because the classifier can miss indirect references. It falls back to Local on CLI failure. Recognized local date and time requests use the laptop clock. Continuations stay local. Answers show Local or Cloud without vendor names. Generated answer text is unfiltered. Do not submit sensitive data. Cloud uses the host's account allowance. Keep FastAPI bound to 127.0.0.1 because the chat route has no account access check. Do not deploy this personal trial.

## V0.5 document demo

Install backend requirements including pypdf 7.3.1, restart FastAPI and refresh Vite. Guests and signed-in learners can attach up to six files using + beside the microphone. Choose PDF (text, up to 80 pages), UTF-8 TXT, PNG, JPEG or WebP up to 5 MiB each. Images up to 16 megapixels use bundled Tesseract.js English OCR in the browser. Only extracted text reaches FastAPI. Select one file for questions or General chat to pause document study. Removing a file preserves chat and earlier source excerpts. Clear conversation separately to discard visible history. Sign in for graded practice.

The server keeps up to 12 session documents in RAM. Sign-out, removal, eviction or restart discards them. Refresh loses the attachment handle. Avoid sensitive files. Scanned PDFs need separate text extraction. Up to 500 overlapping chunks of 120 words each are scored by inverse document frequency of matching terms. Specific questions use up to three ranked excerpts. For an overview, ask "Tell me what concepts are in the PDF". ATHENA samples up to eight excerpts across the document (3,200 characters total). Expand sources to check pages. Topics outside the sample may be missed. Keyword matches can be irrelevant and generated citations can be wrong. Verify against the expandable sources.

### Document narration
Restart FastAPI and refresh the frontend together. With a saved English neural voice and sound enabled, entering chat preloads the voice model silently. Answers stream into chat, followed by page excerpts. The player prepares one segment ahead. CPU load can still cause pauses. Stop audio cancels queued playback. Stop reply also interrupts generation.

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

NetworkX checks a curated directed acyclic graph of 32 topics across Pandas, SQL, data structures and Java/Spring Boot. An edge points from prerequisite to dependent. The planner uses ancestors and topological sorting, preferring lower recall among available topics. Topic aliases use the lowest matching estimate. A broad track goal favors its lowest estimated non-strong topic or a default destination. Without a mapped goal, the lowest non-strong result is used when available. An unmapped result gets a review suggestion only. This graph is not automatically extracted from PDFs. Tasks are authored practice suggestions. No cloud requests or automatic assessment of task completion.

### Conversational follow-ups and microphone timing
English local chat uses recent context to discuss the latest claim or workflow without forcing a quiz after every explanation. Explicit requests can change the task. Expressions of frustration prompt calmer wording. The local model can still misjudge a claim or miss an emotional cue. Document chat continues to use retrieved excerpts separately.

The mic uses per-recording level variation and both elapsed time and 150 quiet 20 ms frames. After the capture track closes, Mic off indicates that recognition may still be processing. This is a heuristic, so changing background noise or soft speech can affect timing. Check two successive commands with the actual input device.

### Semester 1 integration checks
Mic captures overlapping windows for the Silero detector bundled with faster-whisper on local FastAPI. The energy timer provides fallback. Browser tests use mocked sound. Live weather uses [Open-Meteo forecasts](https://open-meteo.com/en/docs) and [city geocoding](https://open-meteo.com/en/docs/geocoding-api) independently of cloud tutoring. City lookups require internet. Optional cloud tutoring now accepts general questions and responds to emotional language. The assistant cannot measure a person's emotional state. See SEMESTER_1_DEMO.md for visual examples and local verification.

## Verify graph-assisted document answers

Sign in, upload [ATHENA-study-check.pdf](./ATHENA-study-check.pdf) and ask “Which key does GroupBy use in our exercise?” Check for CampusCode on page 3. Expand the sources to verify GroupBy on page 3 and prerequisites Column selection on page 2 and DataFrame on page 1. Ask “Volcanoes?” and check for a local general answer without file citations. Remove the file when finished.

Run `.\backend\.venv\Scripts\python.exe backend\check_accounts.py --semester` from the project root with MySQL binaries on PATH for a disposable account and real local model check. This also tests quiz evidence and roadmap changes.

Retrieval uses keyword overlap and NetworkX prerequisite traversal. A supported target can bring in up to two distinct prerequisite excerpts from the same upload. Unmapped topics use ordinary search. Documents stay local with Qwen2.5. General chat can use OpenAI Codex through ChatGPT sign-in after opt-in.

### Study follow-ups and layout
At 900 CSS pixels and above the chat uses 60% on the left and ATHENA uses 40% on the right. Broad exam questions sample up to three numbered module, chapter or unit headings. Ask “What about the other modules?” to sample up to six remaining headings. Without recognizable headings the app samples excerpts and prefers unseen pages. This is a study suggestion, not an exam forecast. For zero matches the UI requests local general help without document citations. The API defaults to retrieval-only on misses.

### Semester 1 live Q&A

Use ordinary chat and tap the ATHENA dial for each question. Pause for three seconds or tap again to finish. Escape cancels. Unmute for speech. Ordinary chat includes recent turns and saved learning preferences. Use a fresh guest session before screen sharing if you want a clean conversation.

### Local semantic retrieval

Run `.\backend\.venv\Scripts\python.exe backend\setup_search.py` once after installing backend requirements. The script downloads a pinned quantized Xenova/all-MiniLM-L6-v2 encoder and tokenizer, checks both files and keeps them outside Git. Searches run offline. Without these files, keyword and prerequisite search still work.

For missing or weak keyword matches, the CPU encoder ranks excerpts by cosine similarity. The first semantic search indexes the current upload in RAM. Removal and eviction release its index. Results use a provisional 0.43 minimum similarity, retain up to three nearby matches and cite original pages. This is a local exact vector search without ChromaDB. Verify the excerpts, especially for ambiguous or long passages.

New quizzes rank fresh evidence on weak terms ahead of unknown and strong terms. Existing quiz indices stay stable. Knowledge gaps flag low recall or a recent miss separately from untested prerequisites. Quiz grading supports short terms. Generated category lists with two to six distinct labeled bullets can become expandable concept diagrams. Diagram coverage depends on the answer structure.

### Upload without a question
Choose a file with +. The upload starts immediately. With an empty message ATHENA reports extracted text and asks what to do next. Choose Summarize, Explain concepts or Exam questions, or use voice. The last file in a batch is selected. File readiness is a local extraction status, not a generated summary.

### Optional hands-free voice

Open ATHENA on localhost, allow microphone access and select Enable hands-free. Leave the tab visible and the computer awake. With an empty composer and no active answer, say “Athena” or “Hey Athena” alone. Wait for the greeting, then ask one question. After three seconds of quiet, recording ends and wake listening continues. Muting silences responses, including the greeting.

The microphone stays active while armed. Short candidate audio windows are checked in memory by local Vosk (backend/models/vosk-model-small-en-in-0.4). Wake detection does not use a cloud service. Submitted questions follow the same routing as the manual mic. A nearby person or TV could trigger it. Say “Turn off Athena” alone, press Escape or use the off button to release the mic. Check the browser mic indicator. Switching tabs, closing the page or opening Settings disables standby. Re-enable manually. The mic icon and circular dial still work independently.

### Evidence-based tutoring

Sign in, open My learning profile & graph, set a goal such as Learn GroupBy and enable Remember quiz terms before practice. With saved term labels disabled, aggregate counts remain available and individual subjects do not drive chat. New labels are collected only on subsequent answers. Explicit sign-in can speak a progress greeting if sound is enabled. Automatic session restoration remains silent.

In General chat, ask about a mapped topic or ask “What should I study next?” ATHENA looks up the authenticated account and ranks previously assessed concepts on the requested prerequisite path by estimated recall. The lowest estimate determines whether the tutor reviews a prerequisite, reinforces a skill or applies the target concept. Untested nodes remain visible and are excluded from this calculation. These are recall estimates from short-answer evidence. They cannot establish programming proficiency.

Open Why this lesson? to inspect the evidence count, estimate and chosen activity. These lessons use the local model. The graph lets you select a topic and request a lesson when the composer is empty. Document chat stays scoped to the selected file. A generated response may still contain errors, even with the correct study decision.

### Test the Windows-hosted build from a Mac

Use two devices you control on a trusted network. Leave FastAPI running at 127.0.0.1:8000 and the Vite frontend at localhost:5173 on Windows. Enable Remote Login on the Mac under System Settings → General → Sharing and restrict access to your Mac user. Copy the username and address shown beside ssh.

From the Windows project directory, run `node test-mac.mjs username@mac-address` with those values. Check the host fingerprint before accepting the first connection. Enter the Mac account password in the terminal if asked. Keep this terminal running. Open http://127.0.0.1:5173 in Chrome on the Mac. Use http://127.0.0.1:8000/api/health to check the backend. Both forwarded ports must be free on the Mac. Anyone with local access on the Mac may be able to use these forwarded services during the session.

The Mac handles browser interaction and microphone permission. Windows runs the model and receives requests, including audio for local transcription and uploaded study material. Start with a guest session and synthetic notes. To finish, press Ctrl+C in the Windows tunnel terminal and turn off Remote Login if it was previously off. No public server bind is required. The optional --check argument only prints resolved forwarding settings.

Hands-free status shows Ask now after the greeting. The active microphone feeds question capture directly. Three seconds of silence ends the recording, then local transcription may take additional time. Say Athena again for the next question.

Completed tutoring replies invite a next step. If the model omits a closing question, the interface can append an authored Next step prompt to the displayed and narrated answer. This does not activate the microphone.

With hands-free enabled and the composer empty, say Athena alone during an answer to interrupt. Wait for the greeting to finish or Ask now before your new question. Headphones can reduce speaker echo.

A delayed wake check can miss one command. Repeat the wake word or use Mic. Three consecutive timeouts disable hands-free without cancelling a pending chat answer.

Turning off hands-free releases the microphone while ongoing replies and narration continue. Use Stop reply or Stop audio separately. For a newly attached printed English image, ask "What does this image say?" for original OCR text or "Explain this screenshot" for a local explanation grounded in the text. OCR can misread characters and cannot interpret non-text visuals.
