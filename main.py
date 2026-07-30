"""
Python Language Translator - Interactive CLI Utility
Run translations directly in terminal with Python.
"""

import sys
from translator import translator_service, SUPPORTED_LANGUAGES


def print_banner():
    print("=" * 60)
    print("      PYTHON UNIVERSAL LANGUAGE TRANSLATOR")
    print("=" * 60)


def list_popular_languages():
    popular = ["en", "es", "fr", "de", "hi", "zh-cn", "ja", "ar", "ru", "pt", "it", "ko"]
    print("\nPopular Languages:")
    for code in popular:
        if code in SUPPORTED_LANGUAGES:
            item = SUPPORTED_LANGUAGES[code]
            print(f"  [{code:5s}] -> {item['name']}")
    print("  Type 'list' anytime to view all 100+ supported languages.")
    print("-" * 60)


def list_all_languages():
    print("\nSupported Languages:")
    for code, item in sorted(SUPPORTED_LANGUAGES.items(), key=lambda x: x[1]['name']):
        if code != 'auto':
            print(f"  [{code:6s}] -> {item['name']}")
    print("-" * 60)


def main():
    print_banner()
    list_popular_languages()

    while True:
        try:
            print("\nEnter Text to Translate (or 'exit' to quit, 'list' for languages):")
            text = input("> ").strip()

            if not text:
                continue

            if text.lower() in ["exit", "quit", "q"]:
                print("\nGoodbye! Have a great day!\n")
                break

            if text.lower() == "list":
                list_all_languages()
                continue

            # Source language
            source_input = input("Source Language Code (press Enter for Auto-Detect 'auto'): ").strip().lower()
            if not source_input:
                source_input = "auto"

            # Target language
            target_input = input("Target Language Code (press Enter for English 'en'): ").strip().lower()
            if not target_input:
                target_input = "en"

            print("\n[...] Translating...")
            result = translator_service.translate(
                text=text,
                source_lang=source_input,
                target_lang=target_input
            )

            if result.get("success"):
                src_name = SUPPORTED_LANGUAGES.get(result.get("detected_source_lang"), {}).get("name", result.get("source_lang"))
                tgt_name = SUPPORTED_LANGUAGES.get(target_input, {}).get("name", target_input)

                print("\n" + "=" * 60)
                print(f" Source [{src_name}]: {result['original_text']}")
                print("-" * 60)
                print(f" Result [{tgt_name}]: {result['translated_text']}")
                print(f" Engine: {result.get('engine', 'Google Translate API')}")
                print("=" * 60)
            else:
                print(f"\n[ERROR] Translation Error: {result.get('error')}")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            sys.exit(0)
        except Exception as e:
            print(f"\n[ERROR] Unexpected error: {e}")


if __name__ == "__main__":
    main()
