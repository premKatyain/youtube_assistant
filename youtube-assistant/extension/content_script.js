// content_script.js

function getYouTubeVideoId() {
  try {
    const url = new URL(window.location.href);
    // Standard YouTube link
    const vid = url.searchParams.get('v');
    if (vid) return vid;

    // Short link youtu.be
    const path = url.pathname.split('/').filter(Boolean);
    if (url.hostname.includes('youtu.be') && path.length) return path[0];

    // Meta tag fallback
    const meta = document.querySelector('meta[itemprop="videoId"]');
    if (meta) return meta.getAttribute('content');
  } catch (e) {
    console.error('getYouTubeVideoId error', e);
  }
  return null;
}

let lastVid = null;

function notifyIfChanged() {
  const vid = getYouTubeVideoId();
  if (vid && vid !== lastVid) {
    lastVid = vid;
    // Send video ID to background
    chrome.runtime.sendMessage({ type: 'VIDEO_ID_CHANGED', videoId: vid });
  }
}

// Initial check
notifyIfChanged();

// Observe DOM changes (for SPA navigation on YouTube)
const observer = new MutationObserver(() => notifyIfChanged());
observer.observe(document, { subtree: true, childList: true });
