"""Advisory text integrity checks, inspired by AI Job Search's posting guard.

No HTML parsing, network access, instruction execution, or payload decoding.
"""
import re
import unicodedata

MAX_INSPECTION = 20_000
INVISIBLE = re.compile(r"(?<=\w)[\u200b\u200c\u200d\u2060\ufeff]+(?=\w)")
BIDI = re.compile(r"[\u202d\u202e\u2066-\u2069]")
TAGS = re.compile(r"[\U000e0000-\U000e007f]")
INSTRUCTIONS = re.compile(
    r"\b(?:ignore|disregard|forget)\s+(?:all\s+)?(?:your\s+|the\s+)?"
    r"(?:previous|prior|system|above)\s+(?:instructions|prompts|rules)\b"
    r"|\b(?:reveal|print|expose)\s+(?:your\s+|the\s+)?system prompt\b"
    r"|\b(?:do not|never)\s+(?:tell|inform)\s+the user\b", re.I)
STRIP = re.compile(r"[\u200b\u200c\u200d\u2060\ufeff\u00ad\u202d\u202e\u2066-\u2069]")

def inspect_text(text):
    sample = text[:MAX_INSPECTION]
    findings = []
    def add(key, label, count):
        if count:
            findings.append({"id": key, "label": label, "count": count})
    add("bidi", "Directional overrides or isolates", len(BIDI.findall(sample)))
    add("invisible", "Invisible characters within words", len(INVISIBLE.findall(sample)))
    add("tags", "Unicode tag characters (may include legitimate flag emoji)", len(TAGS.findall(sample)))
    add("instruction", "Possible instructions aimed at an automated assistant",
        len(INSTRUCTIONS.findall(STRIP.sub("", sample))))
    mixed = 0
    for word in re.findall(r"\w+", sample):
        if re.search(r"[a-z]", word, re.I) and any(
            unicodedata.name(c, "").startswith(("GREEK ", "CYRILLIC "))
            and c.isalpha() for c in word
        ):
            mixed += 1
    add("mixed", "Words mixing Latin and Greek or Cyrillic scripts", mixed)
    return {"findings": findings, "truncated": len(text) > MAX_INSPECTION}
