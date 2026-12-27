import requests
from deep_translator import GoogleTranslator, MyMemoryTranslator

text = "How are you?"

print("--- Google ---")
try:
    print("OK:", GoogleTranslator(source="en", target="te").translate(text))
except Exception as e:
    print("FAILED:", type(e).__name__, str(e)[:200])

print("--- Google web status ---")
try:
    r = requests.get("https://translate.google.com/m", params={"sl": "en", "tl": "te", "q": text}, timeout=15)
    print("HTTP status:", r.status_code)
except Exception as e:
    print("FAILED:", type(e).__name__, str(e)[:200])

print("--- MyMemory ---")
try:
    print("OK:", MyMemoryTranslator(source="en-GB", target="te-IN").translate(text))
except Exception as e:
    print("FAILED:", type(e).__name__, str(e)[:200])