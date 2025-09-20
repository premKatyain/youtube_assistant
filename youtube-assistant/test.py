import requests

resp = requests.post("http://127.0.0.1:5000/ask", json={
    "video_id": "Gfr50f6ZBvo",
    "question": "Can you summarize the video?"
})

print(resp.json())
