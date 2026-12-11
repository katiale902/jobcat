"""Local format-only North American recruitment contact checks."""
import re

# Require separated groups or a country prefix to avoid matching IDs.
PATTERN = re.compile(r"(?<![\w+])(?:\+1[ .-]*)?(?:\([2-9]\d{2}\)[ .-]*|[2-9]\d{2}[ .-]+)[2-9]\d{2}[ .-]+\d{4}(?![\w-])", re.ASCII)
def normalize_phone(value):
    value = value.strip()
    if not re.fullmatch(r"\+?[0-9 ().-]{10,30}", value):
        return None
    digits = re.sub(r"[^0-9]", "", value)
    if len(digits)==11 and digits.startswith("1"):
        digits=digits[1:]
    elif value.startswith("+"):
        return None
    if not re.fullmatch(r"[2-9][0-9]{2}[2-9][0-9]{6}",digits):
        return None
    return "+1"+digits

def inspect_phones(text):
    numbers=set()
    for match in PATTERN.finditer(text[:20000]):
        number=normalize_phone(match.group())
        if number:
            numbers.add(number)
        if len(numbers)>=20:
            break
    return {"count":len(numbers),"masked":[n[:5]+"***"+n[-4:] for n in sorted(numbers)],
            "truncated":len(text)>20000,"status":"format only; ownership, location, carrier and reputation unverified"}
