"""Validate an explicitly supplied Jobcat Lens handoff; never fetch its URL."""
import json
from urllib.parse import urlsplit
from .jobs import JobcatError, validate_web_url

def parse_lens_handoff(raw):
    if not isinstance(raw, str) or len(raw.encode("utf-8")) > 65536:
        raise JobcatError("Handoff exceeds 64 KiB.")
    try:
        data = json.loads(raw)
    except (ValueError, RecursionError) as exc:
        raise JobcatError("Invalid handoff JSON.") from exc
    if not isinstance(data, dict) or data.get("schema") != "jobcat-lens-handoff-v1":
        raise JobcatError("Unsupported handoff format.")
    result = {}
    for key, limit in (("title",160),("company",160),("url",2048),("description",20000)):
        value = data.get(key, "")
        if not isinstance(value,str) or len(value)>limit or "\x00" in value:
            raise JobcatError("Invalid handoff field: " + key)
        result[key]=value.strip()
    if not all(result[key] for key in ("title","company","url")):
        raise JobcatError("Title, employer and URL are required.")
    try:
        url = urlsplit(result["url"])
        if url.scheme != "https" or not url.hostname or url.username is not None or url.password is not None:
            raise ValueError("invalid URL")
        if any(c.isspace() or ord(c)<32 for c in result["url"]) or "\\" in result["url"]:
            raise ValueError("invalid URL")
        validate_web_url(result["url"], require_https=True)
    except ValueError as exc:
        raise JobcatError("Use a valid HTTPS URL without credentials.") from exc
    return result
