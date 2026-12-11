"""Conservative US market classification; no inference from employer nationality."""
import re

US = re.compile(r"^(?:us|usa|u\.s\.|u\.s\.a\.|united states(?: of america)?)(?:$|[\s,;|/-])", re.I)
WORLD = re.compile(r"^(?:worldwide|global|anywhere|remote worldwide|work from anywhere)$", re.I)
FOREIGN = re.compile(r"^(?:canada|united kingdom|uk|germany|france|india|australia|china|japan|south korea|mexico|brazil|ireland|spain|portugal|netherlands|poland)(?:$|[,;|/])",re.I)

STATES = frozenset("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split())

def market_status(country, location):
    c, loc = str(country or "").strip(), str(location or "").strip()
    # Explicit conflicting metadata needs review rather than an optimistic guess.
    if c and US.search(c):
        return "unknown" if FOREIGN.search(loc) else "us"
    if FOREIGN.search(c):
        return "unknown" if US.search(loc) else "outside"
    if US.search(loc) or re.search(r",\s*(?:United States|USA|U\.S\.)$",loc,re.I):
        return "us"
    if FOREIGN.search(loc):
        return "outside"
    if (not c or c == loc) and "," in loc and loc.rsplit(",",1)[-1].strip() in STATES:
        return "us"
    if WORLD.fullmatch(c) or WORLD.fullmatch(loc):
        return "unknown"  # global does not establish specific US eligibility
    return "unknown"
