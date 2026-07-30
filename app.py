"""
Flask Web Application for Universal Language Translator
Serves the web UI and provides translation REST APIs.
"""

from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS
from translator import translator_service, SUPPORTED_LANGUAGES

app = Flask(__name__)
CORS(app)


@app.route("/")
def index():
    """Render main application homepage."""
    return render_template("index.html")


@app.route("/api/languages", methods=["GET"])
def get_languages():
    """Return dictionary of supported languages."""
    return jsonify({
        "success": True,
        "languages": SUPPORTED_LANGUAGES
    })


@app.route("/api/translate", methods=["POST"])
def translate_text():
    """
    Translate text endpoint.
    JSON payload: { "text": "...", "source_lang": "...", "target_lang": "..." }
    """
    try:
        data = request.get_json(force=True) or {}
        text = data.get("text", "")
        source_lang = data.get("source_lang", "auto")
        target_lang = data.get("target_lang", "en")

        if not text or not text.strip():
            return jsonify({
                "success": True,
                "translated_text": "",
                "original_text": "",
                "source_lang": source_lang,
                "target_lang": target_lang
            })

        result = translator_service.translate(
            text=text,
            source_lang=source_lang,
            target_lang=target_lang
        )

        return jsonify(result)

    except Exception as e:
        print(f"[API Translate Error]: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/detect", methods=["POST"])
def detect_language():
    """
    Detect language endpoint.
    JSON payload: { "text": "..." }
    """
    try:
        data = request.get_json(force=True) or {}
        text = data.get("text", "")
        detection = translator_service.detect_language(text)
        return jsonify({
            "success": True,
            "detection": detection
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/tts", methods=["POST"])
def text_to_speech():
    """
    Text to Speech endpoint.
    JSON payload: { "text": "...", "lang": "..." }
    Returns MP3 audio stream.
    """
    try:
        data = request.get_json(force=True) or {}
        text = data.get("text", "")
        lang = data.get("lang", "en")

        if not text:
            return jsonify({"error": "No text provided"}), 400

        audio_bytes = translator_service.generate_tts_bytes(text, lang)
        if audio_bytes:
            return Response(audio_bytes, mimetype="audio/mpeg")
        else:
            return jsonify({"error": "TTS generation failed"}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("=" * 60)
    print(" [SERVER] Starting Language Translator Server on http://127.0.0.1:5000")
    print("=" * 60)
    app.run(host="0.0.0.0", port=5000, debug=True)
