# Voice Support Assistant

A browser voice interface backed by a support API. Speak a question, see the transcript, inspect the knowledge article used, and hear a proposed answer. Replies are drafts; the user explicitly approves them before any simulated support action.

## Run

```bash
export OPENAI_API_KEY=... # optional; server-side only
python3 server.py
```

Open `http://localhost:8765` in a browser with `SpeechRecognition` and `speechSynthesis` support, allow microphone access, and select **Listen**. Without a key, a deterministic local fallback uses the same approved knowledge. Text input remains available if speech recognition is unsupported. The browser supplies speech recognition and synthesis; those capabilities vary by browser and may use a vendor speech service. No recording is saved by this application.

The server retrieves a short approved answer from `knowledge.json`, then optionally asks the model to draft a response grounded in that text. It returns article ID, source title, reply, and mode. The interface shows the source and transcript before speech playback. It never sends an email or changes a ticket.

## Verify

`python3 -m unittest discover -s tests -v`

Next: use recorded consented test utterances to measure intent accuracy, answer faithfulness, time to first response, interruptions, and accent robustness. Add streaming audio and server-side STT/TTS as a separate experiment when these baseline measurements are available.
