# ATHENA · Semester 1 demonstration

Run the two services using README.md and open the same localhost address in Chrome or Edge. Keep the laptop connected to power. Only weather and optional cloud tutoring need internet if the local models and voice are installed.

## 1. Personalization and interruption

Sign in and save a voice. Refresh to check the username and preferences. Start a longer explanation, then press Mic mid-answer. Say “Explain that with a smaller example” and pause. Confirm that playback stops, the microphone turns off after about three seconds of quiet and the new message appears once. A second press finishes early. Escape cancels. Physical microphone and speaker quality must be checked on the demo laptop.

## 2. Visual lessons

Try these separately in ordinary chat.

- Explain Pandas GroupBy. Switch between average and total, then adjust a mark.
- Plot y = x^2. Move x to −3 and check that y is 9.
- Explain how to create a Spring Boot project. Step through generation, extraction and setup.
- Explain Spring Boot REST architecture. Follow a request through each layer.
- Chart: Java 4.5 ms, Python 10 ms. Confirm the chart reproduces the entered measurements.

Topic diagrams and worked examples are authored teaching aids. The function plot supports a bounded family of simple polynomials. Generated process arrows and number series are parsed as text. A graph may be absent if the answer has no supported structure.

## 3. Adaptive learning

Save Learn GroupBy as the profile goal and enable remembering quiz terms. Use + beside the microphone to attach an English text PDF or TXT. Add a screenshot of printed English notes. Switch between files and remove the screenshot with ×. Confirm earlier messages remain. Ask what concepts it covers and inspect source pages. Select Quiz me and check an answer. Note the term recall estimate, retry a missed item, then verify the retry did not increase counted evidence. The roadmap considers additional distinct passages. This is a small curated curriculum with provisional recall estimates.

## 4. Live services

Remove the document. Ask “What is today's weather?” and enter a city in the city field or say “Weather in Pune”. Only the parsed city and forecast coordinates are used with Open-Meteo. Verify the place and timestamp. Do not present stale results as current.

For cloud tutoring, open Settings, select Enable ChatGPT and choose Save and return. Try “I feel nervous about a programming exam. Suggest one small study step.” Point out the Cloud or Local label. The optional connection uses Codex CLI signed in through ChatGPT. Earlier turns, documents and saved notes are excluded. Context-dependent follow-ups use the local model. Clear chat to disable cloud help.

## 5. Evidence and scope

Run the following from the project root with MySQL 8 binaries on PATH. Stop the normal backend first if memory is limited. The integration check starts a disposable loopback MySQL instance and FastAPI on a temporary port. It exercises real local text generation with synthetic notes. Cloud calls are mocked.

```powershell
.\backend\.venv\Scripts\python.exe -m unittest discover -s backend -q
node --test frontend/src/*.test.js
npm.cmd --prefix frontend run build
.\backend\.venv\Scripts\python.exe backend/check_accounts.py --semester
```

Remaining limits include noisy-room recognition, semantic ranking accuracy, open-ended assessment and curriculum coverage. Screen understanding and deployment remain Semester 2 work.

## Verify graph-assisted document answers

Sign in, upload [ATHENA-study-check.pdf](./ATHENA-study-check.pdf) and ask “Which key does GroupBy use in our exercise?” Check for CampusCode on page 3. Expand the sources to verify GroupBy on page 3 and prerequisites Column selection on page 2 and DataFrame on page 1. Ask “Volcanoes?” and verify a local general answer without document citations. Remove the file when finished.

Run `.\backend\.venv\Scripts\python.exe backend\check_accounts.py --semester` from the project root with MySQL binaries on PATH for a disposable account and real local model check. This also tests quiz evidence and roadmap changes.

### Examiner questions
Use ordinary chat. Start a fresh guest session before projecting personal content. Unmute, tap the dial and ask “How does ATHENA adapt to a learner?” Check for quiz evidence and roadmap recommendations. Follow with “Why does that help?” and confirm context is preserved.

### Semantic search and adaptation

Upload a TXT containing “The customer can get a refund within fourteen days of purchase.” Ask “How long do buyers have to get their money back?” Verify the cited passage. Try “Volcanoes?” and verify there is no file citation. For a repeatable assessment check, the semester integration command uses disposable accounts to verify a missed Stack question changes the next quiz order. Run it before the demonstration.

## Same question, different evidence

Run the semester integration check above. It creates two temporary learners and asks both “Teach me GroupBy in two sentences.” One learner has two correct DataFrame answers on distinct passages. The other has one missed DataFrame question. Check that the output shows different task selections and recall estimates. These are synthetic histories and do not measure learning gains.

For a live walkthrough, sign in and save Learn GroupBy with term retention enabled before taking a quiz. Upload notes that define DataFrame and complete a scored attempt. Return to General chat. Open My learning profile & graph, follow DataFrame → Column selection → GroupBy, then select GroupBy and choose Teach me GroupBy. Expand Why this lesson? to show the recorded evidence. A retry on the same passage must leave the estimate unchanged. Sign out and sign in to demonstrate the progress greeting.

The quiz result updates a probability. The graph identifies which prerequisites matter. Python selects the activity and the local model explains it. Compare the decision and the generated explanation separately.

### Hands-free handoff
Enable hands-free and say Athena. At Ask now, speak a short question and pause for three seconds. Check for transcription and one user message. Repeat after the reply, then say Turn off Athena and confirm microphone release.

During a spoken answer, say Athena alone. Verify playback stops, the partial reply stays visible, one greeting plays and Ask now appears. Ask another question and repeat. Verify Turn off Athena still releases the mic.

Disable hands-free during a long answer and verify narration continues. Attach a printed English screenshot, ask what the image says and compare its OCR result with the original.
