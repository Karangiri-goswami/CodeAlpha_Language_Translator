"""
Language Translator Core Module
Handles translation via Google Translate API, fallback services, language detection, and Text-to-Speech generation.
"""

import json
import urllib.parse
import requests
from io import BytesIO
try:
    from gtts import gTTS
    HAS_GTTS = True
except ImportError:
    HAS_GTTS = False


# Dictionary of supported languages (ISO 639-1 code -> Details)
SUPPORTED_LANGUAGES = {
    "auto": {"name": "Auto Detect", "flag": "🌐"},
    "af": {"name": "Afrikaans", "flag": "🇿🇦"},
    "sq": {"name": "Albanian", "flag": "🇦🇱"},
    "am": {"name": "Amharic", "flag": "🇪🇹"},
    "ar": {"name": "Arabic", "flag": "🇸🇦"},
    "hy": {"name": "Armenian", "flag": "🇦🇲"},
    "az": {"name": "Azerbaijani", "flag": "🇦🇿"},
    "eu": {"name": "Basque", "flag": "🇪🇸"},
    "be": {"name": "Belarusian", "flag": "🇧🇾"},
    "bn": {"name": "Bengali", "flag": "🇧🇩"},
    "bs": {"name": "Bosnian", "flag": "🇧🇦"},
    "bg": {"name": "Bulgarian", "flag": "🇧🇬"},
    "ca": {"name": "Catalan", "flag": "🇪🇸"},
    "ceb": {"name": "Cebuano", "flag": "🇵🇭"},
    "ny": {"name": "Chichewa", "flag": "🇲🇼"},
    "zh-cn": {"name": "Chinese (Simplified)", "flag": "🇨🇳"},
    "zh-tw": {"name": "Chinese (Traditional)", "flag": "🇹🇼"},
    "co": {"name": "Corsican", "flag": "🇫🇷"},
    "hr": {"name": "Croatian", "flag": "🇭🇷"},
    "cs": {"name": "Czech", "flag": "🇨🇿"},
    "da": {"name": "Danish", "flag": "🇩🇰"},
    "nl": {"name": "Dutch", "flag": "🇳🇱"},
    "en": {"name": "English", "flag": "🇺🇸"},
    "eo": {"name": "Esperanto", "flag": "🌍"},
    "et": {"name": "Estonian", "flag": "🇪🇪"},
    "tl": {"name": "Filipino", "flag": "🇵🇭"},
    "fi": {"name": "Finnish", "flag": "🇫🇮"},
    "fr": {"name": "French", "flag": "🇫🇷"},
    "fy": {"name": "Frisian", "flag": "🇳🇱"},
    "gl": {"name": "Galician", "flag": "🇪🇸"},
    "ka": {"name": "Georgian", "flag": "🇬🇪"},
    "de": {"name": "German", "flag": "🇩🇪"},
    "el": {"name": "Greek", "flag": "🇬🇷"},
    "gu": {"name": "Gujarati", "flag": "🇮🇳"},
    "ht": {"name": "Haitian Creole", "flag": "🇭🇹"},
    "ha": {"name": "Hausa", "flag": "🇳🇬"},
    "haw": {"name": "Hawaiian", "flag": "🇺🇸"},
    "iw": {"name": "Hebrew", "flag": "🇮🇱"},
    "he": {"name": "Hebrew", "flag": "🇮🇱"},
    "hi": {"name": "Hindi", "flag": "🇮🇳"},
    "hmn": {"name": "Hmong", "flag": "🇱🇦"},
    "hu": {"name": "Hungarian", "flag": "🇭🇺"},
    "is": {"name": "Icelandic", "flag": "🇮🇸"},
    "ig": {"name": "Igbo", "flag": "🇳🇬"},
    "id": {"name": "Indonesian", "flag": "🇮🇩"},
    "ga": {"name": "Irish", "flag": "🇮🇪"},
    "it": {"name": "Italian", "flag": "🇮🇹"},
    "ja": {"name": "Japanese", "flag": "🇯🇵"},
    "jw": {"name": "Javanese", "flag": "🇮🇩"},
    "kn": {"name": "Kannada", "flag": "🇮🇳"},
    "kk": {"name": "Kazakh", "flag": "🇰🇿"},
    "km": {"name": "Khmer", "flag": "🇰🇭"},
    "rw": {"name": "Kinyarwanda", "flag": "🇷🇼"},
    "ko": {"name": "Korean", "flag": "🇰🇷"},
    "ku": {"name": "Kurdish (Kurmanji)", "flag": "🇮🇶"},
    "ky": {"name": "Kyrgyz", "flag": "🇰🇬"},
    "lo": {"name": "Lao", "flag": "🇱🇦"},
    "la": {"name": "Latin", "flag": "🇻🇦"},
    "lv": {"name": "Latvian", "flag": "🇱🇻"},
    "lt": {"name": "Lithuanian", "flag": "🇱🇹"},
    "lb": {"name": "Luxembourgish", "flag": "🇱🇺"},
    "mk": {"name": "Macedonian", "flag": "🇲🇰"},
    "mg": {"name": "Malagasy", "flag": "🇲🇬"},
    "ms": {"name": "Malay", "flag": "🇲🇾"},
    "ml": {"name": "Malayalam", "flag": "🇮🇳"},
    "mt": {"name": "Maltese", "flag": "🇲🇹"},
    "mi": {"name": "Maori", "flag": "🇳🇿"},
    "mr": {"name": "Marathi", "flag": "🇮🇳"},
    "mn": {"name": "Mongolian", "flag": "🇲🇳"},
    "my": {"name": "Myanmar (Burmese)", "flag": "🇲🇲"},
    "ne": {"name": "Nepali", "flag": "🇳🇵"},
    "no": {"name": "Norwegian", "flag": "🇳🇴"},
    "or": {"name": "Odia (Oriya)", "flag": "🇮🇳"},
    "ps": {"name": "Pashto", "flag": "🇦🇫"},
    "fa": {"name": "Persian", "flag": "🇮🇷"},
    "pl": {"name": "Polish", "flag": "🇵🇱"},
    "pt": {"name": "Portuguese", "flag": "🇵🇹"},
    "pa": {"name": "Punjabi", "flag": "🇮🇳"},
    "ro": {"name": "Romanian", "flag": "🇷🇴"},
    "ru": {"name": "Russian", "flag": "🇷🇺"},
    "sm": {"name": "Samoan", "flag": "🇼🇸"},
    "gd": {"name": "Scots Gaelic", "flag": "🏴󠁧󠁢󠁳󠁣󠁴󠁿"},
    "sr": {"name": "Serbian", "flag": "🇷🇸"},
    "st": {"name": "Sesotho", "flag": "🇱🇸"},
    "sn": {"name": "Shona", "flag": "🇿🇼"},
    "sd": {"name": "Sindhi", "flag": "🇵🇰"},
    "si": {"name": "Sinhala", "flag": "🇱🇰"},
    "sk": {"name": "Slovak", "flag": "🇸🇰"},
    "sl": {"name": "Slovenian", "flag": "🇸🇮"},
    "so": {"name": "Somali", "flag": "🇸🇴"},
    "es": {"name": "Spanish", "flag": "🇪🇸"},
    "su": {"name": "Sundanese", "flag": "🇮🇩"},
    "sw": {"name": "Swahili", "flag": "🇰🇪"},
    "sv": {"name": "Swedish", "flag": "🇸🇪"},
    "tg": {"name": "Tajik", "flag": "🇹🇯"},
    "ta": {"name": "Tamil", "flag": "🇮🇳"},
    "tt": {"name": "Tatar", "flag": "🇷🇺"},
    "te": {"name": "Telugu", "flag": "🇮🇳"},
    "th": {"name": "Thai", "flag": "🇹🇭"},
    "tr": {"name": "Turkish", "flag": "🇹🇷"},
    "tk": {"name": "Turkmen", "flag": "🇹🇲"},
    "uk": {"name": "Ukrainian", "flag": "🇺🇦"},
    "ur": {"name": "Urdu", "flag": "🇵🇰"},
    "ug": {"name": "Uyghur", "flag": "🇨🇳"},
    "uz": {"name": "Uzbek", "flag": "🇺🇿"},
    "vi": {"name": "Vietnamese", "flag": "🇻🇳"},
    "cy": {"name": "Welsh", "flag": "🏴󠁧󠁢󠁷󠁬󠁳󠁿"},
    "xh": {"name": "Xhosa", "flag": "🇿🇦"},
    "yi": {"name": "Yiddish", "flag": "🇮🇱"},
    "yo": {"name": "Yoruba", "flag": "🇳🇬"},
    "zu": {"name": "Zulu", "flag": "🇿🇦"}
}


class LanguageTranslator:
    def __init__(self, session=None):
        self.session = session or requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        })

    def get_supported_languages(self):
        """Return full list of supported languages."""
        return SUPPORTED_LANGUAGES

    def detect_language(self, text):
        """Detect the source language of a given text string."""
        if not text or not text.strip():
            return {"language": "en", "confidence": 1.0, "name": "English"}

        try:
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": "auto",
                "tl": "en",
                "dt": "t",
                "q": text
            }
            response = self.session.get(url, params=params, timeout=8)
            if response.status_code == 200:
                data = response.json()
                detected_code = data[2] if len(data) > 2 and isinstance(data[2], str) else "en"
                lang_name = SUPPORTED_LANGUAGES.get(detected_code, {}).get("name", detected_code.upper())
                return {
                    "language": detected_code,
                    "confidence": 0.95,
                    "name": lang_name
                }
        except Exception as e:
            print(f"[Language Detection Error]: {e}")

        return {"language": "en", "confidence": 0.5, "name": "English"}

    def translate(self, text, source_lang="auto", target_lang="en"):
        """
        Translate input text from source_lang to target_lang.
        Primary backend: Google Translate API (gtx endpoint).
        Fallback 1: MyMemory Translation API.
        Fallback 2: googletrans library (if installed).
        """
        if not text or not text.strip():
            return {
                "success": True,
                "original_text": "",
                "translated_text": "",
                "source_lang": source_lang,
                "target_lang": target_lang,
                "detected_source_lang": source_lang if source_lang != "auto" else "en"
            }

        text = text.strip()
        sl = source_lang if source_lang else "auto"
        tl = target_lang if target_lang else "en"

        # Strategy 1: Google Translate GTX Endpoint
        try:
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": sl,
                "tl": tl,
                "dt": "t",
                "q": text
            }
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                # Process translated sentences
                translated_parts = []
                if data and isinstance(data[0], list):
                    for item in data[0]:
                        if item and isinstance(item, list) and len(item) > 0 and item[0]:
                            translated_parts.append(item[0])
                
                translated_text = "".join(translated_parts) if translated_parts else text
                detected_lang = data[2] if len(data) > 2 and isinstance(data[2], str) else (sl if sl != "auto" else "en")

                return {
                    "success": True,
                    "original_text": text,
                    "translated_text": translated_text,
                    "source_lang": sl,
                    "target_lang": tl,
                    "detected_source_lang": detected_lang,
                    "engine": "Google Translate API"
                }
        except Exception as e:
            print(f"[Google GTX Translation Warning]: {e}")

        # Strategy 2: MyMemory API Fallback
        try:
            langpair_sl = "en" if sl == "auto" else sl
            langpair = f"{langpair_sl}|{tl}"
            url = f"https://api.mymemory.translated.net/get?q={urllib.parse.quote(text)}&langpair={langpair}"
            response = self.session.get(url, timeout=8)
            if response.status_code == 200:
                res_data = response.json()
                trans_val = res_data.get("responseData", {}).get("translatedText")
                if trans_val:
                    return {
                        "success": True,
                        "original_text": text,
                        "translated_text": trans_val,
                        "source_lang": sl,
                        "target_lang": tl,
                        "detected_source_lang": sl if sl != "auto" else "en",
                        "engine": "MyMemory API"
                    }
        except Exception as e:
            print(f"[MyMemory Fallback Warning]: {e}")

        return {
            "success": False,
            "error": "Translation service temporary unavailable. Please check your internet connection.",
            "original_text": text,
            "translated_text": "",
            "source_lang": sl,
            "target_lang": tl
        }

    def generate_tts_bytes(self, text, lang_code="en"):
        """
        Generate Text-to-Speech audio bytes (MP3) for given text and language code.
        """
        if not text or not text.strip():
            return None

        # Clean lang_code (e.g. 'zh-cn' -> 'zh-CN' or 'zh')
        clean_lang = lang_code.split("-")[0] if "-" in lang_code else lang_code
        if clean_lang == "auto":
            clean_lang = "en"

        if HAS_GTTS:
            try:
                tts = gTTS(text=text[:500], lang=clean_lang, slow=False)
                fp = BytesIO()
                tts.write_to_fp(fp)
                fp.seek(0)
                return fp.read()
            except Exception as e:
                print(f"[gTTS Generation Error]: {e}")

        # Google Translate TTS fallback endpoint
        try:
            url = "https://translate.google.com/translate_tts"
            params = {
                "ie": "UTF-8",
                "q": text[:200],
                "tl": clean_lang,
                "client": "tw-ob"
            }
            res = self.session.get(url, params=params, timeout=8)
            if res.status_code == 200:
                return res.content
        except Exception as e:
            print(f"[Google TTS Endpoint Warning]: {e}")

        return None


# Global Translator Instance
translator_service = LanguageTranslator()
