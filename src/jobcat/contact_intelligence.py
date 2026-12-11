"""Descriptive recruitment contact indicators, never a trust score."""
import re
from urllib.parse import urlsplit
DISPOSABLE = frozenset(("mailinator.com","yopmail.com","dispostable.com","tempmail.com"))
PUBLIC = frozenset(("gmail.com","outlook.com","hotmail.com","yahoo.com","icloud.com","proton.me","protonmail.com"))
SHORT = frozenset(("bit.ly","tinyurl.com","t.co","is.gd","ow.ly"))
def inspect_contacts(text):
    sample = text[:20000]
    emails = set(re.findall(r"[\w.+-]+@([a-z0-9.-]+\.[a-z]{2,63})\b",sample,re.I))
    domains = sorted({x.lower() for x in emails})[:20]
    links = []
    for raw in re.findall(r"https?://[^\s<>\"']+",sample,re.I)[:50]:
        try:
            u = urlsplit(raw.rstrip(".,;!?"))
            host = u.hostname
            if not host:
                continue
            notes = []
            if u.scheme.lower() != "https":
                notes.append("Unencrypted HTTP")
            if u.username is not None or u.password is not None:
                notes.append("Embedded user information")
            if host in SHORT:
                notes.append("Shortened destination")
            if "xn--" in host:
                notes.append("Internationalized hostname")
            if notes and {"host":host,"notes":notes} not in links:
                links.append({"host":host,"notes":notes})
        except ValueError:
            continue
    return {"emails":[{"host":h,"type":"disposable-provider list" if h in DISPOSABLE else "public provider" if h in PUBLIC else "unverified domain"} for h in domains],
            "links":links[:20],"words":len(sample.split()),"exclamations":sample.count("!"),
            "truncated":len(text)>20000}
