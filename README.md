# 🌐 Python Universal Language Translator

A feature-rich, high-performance **Language Translator Application** built primarily in **Python** (Flask) and paired with a modern, glassmorphism web interface.

Supported languages include 100+ global languages using Google Translate API (with automatic fallback engines like MyMemory and `googletrans`).

---

## ✨ Features

- 🌐 **100+ Languages Supported**: Translate between over 100 world languages with flag indicators and language names.
- ⚡ **Instant Auto-Translation**: Translates text automatically as you type with debounced input.
- 🔍 **Auto Language Detection**: Automatically detects the source language of input text.
- 🔊 **Text-to-Speech (TTS)**: Listen to audio pronunciations of input text and translations using gTTS and Browser Speech Synthesis.
- 🎤 **Voice Input (Speech-to-Text)**: Translate directly using your microphone.
- 📋 **One-Click Copy**: Copy translations instantly to your clipboard with animated toast feedback.
- 🔄 **Language Swap**: Switch source and target languages with a single click.
- 📜 **Translation History**: Automatically stores recent translations locally for fast retrieval.
- 🌙 **Dark & Light Mode**: Toggle between sleek dark mode and light theme.
- 💻 **Python CLI Support**: Standalone terminal utility (`main.py`) for command-line translations.

---

## 🛠️ Project Structure

```
LanguageTranslator/
├── app.py              # Flask server handling web routes and REST API endpoints
├── translator.py       # Core Python translation engine & TTS service
├── main.py             # Interactive Python CLI tool
├── requirements.txt    # Python package dependencies
├── templates/
│   └── index.html      # HTML5 Web UI template
└── static/
    ├── css/
    │   └── style.css   # Custom CSS design system (Glassmorphism, animations)
    └── js/
        └── main.js     # Frontend JS controller (API integration, speech, history)
```

---

## 🚀 Getting Started

### 1. Requirements & Installation

Make sure Python 3.8+ is installed on your machine. Install the dependencies:

```bash
pip install -r requirements.txt
```

---

### 2. Running the Web Application

Launch the Flask web server:

```bash
python app.py
```

Open your browser and navigate to:
👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

### 3. Running the Python CLI Application

To run translations directly in your terminal:

```bash
python main.py
```

---

## 🛰️ REST API Endpoints

- `GET /api/languages` - Returns JSON map of supported languages.
- `POST /api/translate` - Accepts `{ text, source_lang, target_lang }` and returns translated output + detected language.
- `POST /api/detect` - Accepts `{ text }` and returns detected language info.
- `POST /api/tts` - Accepts `{ text, lang }` and streams an MP3 audio file.

---

## 📜 License

MIT License - Free for personal and academic project use.
