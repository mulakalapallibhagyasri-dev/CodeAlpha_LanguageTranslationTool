"""CodeAlpha AI Internship - Task 1: Language Translation Tool (Flask)."""
from flask import Flask, jsonify, render_template, request
import time

from deep_translator import GoogleTranslator, MyMemoryTranslator
from deep_translator.exceptions import (
    LanguageNotSupportedException,
    NotValidPayload,
    TooManyRequests,
    TranslationNotFound,
)

app = Flask(__name__)

MAX_CHARS = 5000
# {"english": "en", "telugu": "te", ...} - bundled list, no network call needed
LANGUAGES = GoogleTranslator().get_supported_languages(as_dict=True)

# Backup translator (MyMemory) language codes, e.g. "te" -> "te-IN"
_MM_CODES = list(MyMemoryTranslator(source="en-GB", target="te-IN").get_supported_languages(as_dict=True).values())


def _mymemory_code(code):
    """Convert a Google code ("te", "zh-CN") to a MyMemory code ("te-IN", "zh-CN")."""
    if code in _MM_CODES:
        return code
    for mm in _MM_CODES:
        if mm.split("-")[0].lower() == code.split("-")[0].lower():
            return mm
    return None


def _translate(text, source, target):
    """Google first (one retry), then MyMemory as a backup when Google is busy."""
    last_error = None
    for attempt in range(2):
        try:
            return GoogleTranslator(source=source, target=target).translate(text)
        except TooManyRequests as err:
            last_error = err
            time.sleep(1.5)
        except (NotValidPayload, TranslationNotFound, LanguageNotSupportedException):
            raise
        except Exception as err:  # network problem, blocked, etc.
            last_error = err
            break

    # Backup: MyMemory (limit 500 characters per request)
    if len(text) <= 500:
        mm_target = _mymemory_code(target)
        mm_source = _mymemory_code(source) if source != "auto" else "Autodetect"
        if mm_target and mm_source:
            try:
                translator = MyMemoryTranslator(source="en-GB", target=mm_target)
                translator._source = mm_source
                result = translator.translate(text)
                if result:
                    return result
            except Exception:
                pass
    raise last_error or RuntimeError("translation failed")


@app.route("/")
def index():
    languages = sorted(
        ((code, name.title()) for name, code in LANGUAGES.items()),
        key=lambda item: item[1],
    )
    return render_template("index.html", languages=languages, max_chars=MAX_CHARS)


@app.route("/api/translate", methods=["POST"])
def translate():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    source = data.get("source", "auto")
    target = data.get("target", "en")

    if not text:
        return jsonify(error="Enter some text to translate."), 400
    if len(text) > MAX_CHARS:
        return jsonify(error=f"Text is too long. The limit is {MAX_CHARS} characters."), 400
    if target not in LANGUAGES.values() or (source != "auto" and source not in LANGUAGES.values()):
        return jsonify(error="Choose a valid language."), 400

    try:
        result = _translate(text, source, target)
    except TooManyRequests:
        return jsonify(error="Too many requests. Wait a moment and try again."), 429
    except (NotValidPayload, TranslationNotFound):
        return jsonify(error="No translation found for this text."), 422
    except LanguageNotSupportedException:
        return jsonify(error="This language pair is not supported."), 400
    except Exception:
        return jsonify(error="Translation failed. Check your internet connection and try again."), 502

    return jsonify(translation=result)


if __name__ == "__main__":
    app.run(debug=True)