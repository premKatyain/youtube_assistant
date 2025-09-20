# YouTube LLM Helper — Chrome Extension
## Overview
This extension captures the YouTube video id from the active tab and allows the user to ask LLM-backed questions about the video. The extension forwards the `videoId` and `prompt` to the background script, which calls your server endpoint. You implement `fetchLLMResponse` in `background.js` to connect to your LLM.
## Installing locally
1. Open `chrome://extensions` in Chrome.
2. Toggle **Developer mode** on (top-right).
3. Click **Load unpacked** and select the `youtube-llm-extension` folder.
4. Pin the extension and open it on a YouTube video page.
## Implementing your LLM server
- Host an HTTPS endpoint (recommended) that accepts POST JSON: `{ videoId, prompt }` and returns `{ answer }`.
- Keep API keys only on the server.
## CORS
- If your server is remote, ensure it allows requests from `chrome-extension://*` or add appropriate CORS headers.
## Notes
- Do not store secrets in extension code.
- Test locally first with a simple echo server that returns `{ "answer": "(stub) got: ..." }`.