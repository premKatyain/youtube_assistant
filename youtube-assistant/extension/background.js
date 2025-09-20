// background.js
let currentVideoId = null;

// Listen for content script
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type === 'VIDEO_ID_CHANGED') {
    currentVideoId = msg.videoId;
  } else if (msg.type === 'GET_VIDEO_ID_FROM_TAB') {
    sendResponse({ videoId: currentVideoId });
  } else if (msg.type === 'ASK_LLM') {
    askServer(msg.videoId || currentVideoId, msg.question)
      .then(answer => sendResponse({ ok: true, answer }))
      .catch(err => sendResponse({ ok: false, error: err.message }));
    return true; // Keep sendResponse alive for async
  }
});

// Call Flask server
async function askServer(videoId, question) {
  const resp = await fetch("http://127.0.0.1:5000/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ video_id: videoId, question })
  });
  const data = await resp.json();
  return data.answer;
}
