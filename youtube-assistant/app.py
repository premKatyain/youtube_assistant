from flask import Flask, request, jsonify
from pipeline import build_chain

app = Flask(__name__)

@app.errorhandler(Exception)
def handle_exception(e):
    # Catch any uncaught errors and return JSON instead of HTML
    return jsonify({"error": str(e)}), 500

@app.route("/ask", methods=["POST"])
def ask():
    """
    Input JSON:
    {
        "video_id": "Gfr50f6ZBvo",
        "question": "Can you summarize the video?"
    }
    """
    try:
        data = request.get_json(force=True)
    except Exception:
        return jsonify({"error": "Invalid JSON"}), 400

    video_id = data.get("video_id")
    question = data.get("question")

    if not video_id or not question:
        return jsonify({"error": "Missing video_id or question"}), 400

    chain, error = build_chain(video_id)
    if error:
        return jsonify({"error": error}), 400

    try:
        answer = chain.invoke(question)
        return jsonify({"answer": answer})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
