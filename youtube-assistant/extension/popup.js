const askBtn = document.getElementById('askBtn');
const questionInput = document.getElementById('questionInput');
const answerBox = document.getElementById('answerBox');
const videoIdDisplay = document.getElementById('videoId');
const historyBox = document.getElementById('history');

let currentVideoId = null;

// Load Q&A history from storage
function loadHistory() {
  chrome.storage.local.get(['qaHistory'], (data) => {
    const history = data.qaHistory || [];
    renderHistory(history);
  });
}

function saveToHistory(question, answer) {
  chrome.storage.local.get(['qaHistory'], (data) => {
    let history = data.qaHistory || [];
    history.unshift({ question, answer }); // add on top
    if (history.length > 5) history = history.slice(0, 5); // keep only last 5
    chrome.storage.local.set({ qaHistory: history }, () => {
      renderHistory(history);
    });
  });
}

function renderHistory(history) {
  historyBox.innerHTML = '';
  history.forEach((item) => {
    const div = document.createElement('div');
    div.className = 'qa';
    div.innerHTML = `
      <div class="qa-question">Q: ${item.question}</div>
      <div class="qa-answer">A: ${item.answer}</div>
    `;
    historyBox.appendChild(div);
  });
}

// Function to get video ID from background
function fetchVideoId() {
  chrome.runtime.sendMessage({ type: 'GET_VIDEO_ID_FROM_TAB' }, (resp) => {
    if (resp && resp.videoId) {
      currentVideoId = resp.videoId;
      videoIdDisplay.textContent = currentVideoId;
    } else {
      videoIdDisplay.textContent = "(none)";
    }
  });
}

// Initial setup
fetchVideoId();
loadHistory();

// Listen for the Ask button click
askBtn.addEventListener('click', async () => {
  const question = questionInput.value.trim();
  if (!question) {
    answerBox.textContent = "Please enter a question!";
    return;
  }
  if (!currentVideoId) {
    answerBox.textContent = "Video ID not detected!";
    return;
  }

  // Show spinner while waiting
  answerBox.innerHTML = `<div class="spinner"></div>`;

  chrome.runtime.sendMessage(
    { type: 'ASK_LLM', videoId: currentVideoId, question },
    (resp) => {
      if (!resp) {
        answerBox.textContent = "Error: No response from background script.";
        return;
      }
      if (resp.ok) {
        answerBox.textContent = resp.answer;
        saveToHistory(question, resp.answer);
      } else {
        answerBox.textContent = "Error: " + resp.error;
      }
    }
  );
});
