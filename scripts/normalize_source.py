#!/usr/bin/env python3
"""Canonical source normalization (stdlib only).

URL canonicalization (canonical_url):
  - lowercase the scheme and host; reject URLs that contain credentials;
  - strip default ports (:80 for http, :443 for https);
  - strip tracking query parameters: any key starting with "utm_", plus fbclid, gclid,
    dclid, msclkid, mc_cid, mc_eid, igshid, _hsenc, _hsmi, yclid (case-insensitive);
  - keep the remaining query parameters in their original order;
  - strip the fragment; strip a trailing slash from the path (except the root "/");
  - an empty path becomes "" (so https://Example.com/ == https://example.com).

content_hash:
  SHA-256 hex digest of the normalized text. Text normalization: Unicode NFKC, line
  endings to "\n", runs of whitespace collapsed to one space, leading/trailing
  whitespace removed. Output matches ^[a-f0-9]{64}$.

CLI:
  python3 scripts/normalize_source.py --url URL [--text TEXT]
  echo '{"url": "...", "text": "..."}' | python3 scripts/normalize_source.py
Output: JSON {"canonical_url": ..., "content_hash": ...} (keys present for given inputs).
Errors print {"error": ...} to stderr and exit 2.
"""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
from urllib.parse import parse_qsl, urlsplit, urlunsplit, urlencode

TRACKING_EXACT = {"fbclid", "gclid", "dclid", "msclkid", "mc_cid", "mc_eid", "igshid",
                  "_hsenc", "_hsmi", "yclid"}
DEFAULT_PORTS = {"http": 80, "https": 443}
CONTENT_HASH_RE = re.compile(r"^[a-f0-9]{64}$")


class NormalizationError(ValueError):
    """Raised for invalid input."""


def is_tracking_param(key):
    k = key.lower()
    return k.startswith("utm_") or k in TRACKING_EXACT


def canonical_url(url):
    if not isinstance(url, str) or not url.strip():
        raise NormalizationError("url must be a non-empty string")
    parts = urlsplit(url.strip())
    scheme = parts.scheme.lower()
    if scheme not in DEFAULT_PORTS:
        raise NormalizationError("url must use http or https")
    if parts.username is not None or parts.password is not None:
        raise NormalizationError("url must not contain credentials")
    host = (parts.hostname or "").lower()
    if not host:
        raise NormalizationError("url must have a host")
    if ":" in host and not host.startswith("["):
        host = "[" + host + "]"
    try:
        port = parts.port
    except ValueError:
        raise NormalizationError("url has an invalid port")
    netloc = host if port is None or port == DEFAULT_PORTS[scheme] else f"{host}:{port}"
    path = parts.path
    if path == "/":
        path = ""
    elif path.endswith("/"):
        path = path.rstrip("/")
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not is_tracking_param(k)]
    return urlunsplit((scheme, netloc, path, urlencode(query, doseq=True), ""))


def normalize_text(text):
    if not isinstance(text, str):
        raise NormalizationError("text must be a string")
    t = unicodedata.normalize("NFKC", text)
    t = t.replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"\s+", " ", t).strip()


def content_hash(text):
    return hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()


def process(url=None, text=None):
    if url is None and text is None:
        raise NormalizationError("provide url and/or text")
    out = {}
    if url is not None:
        out["canonical_url"] = canonical_url(url)
    if text is not None:
        out["content_hash"] = content_hash(text)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Canonical URL and content hash normalization")
    ap.add_argument("--url")
    ap.add_argument("--text")
    args = ap.parse_args(argv)
    try:
        url, text = args.url, args.text
        if url is None and text is None:
            data = sys.stdin.read()
            if data.strip():
                payload = json.loads(data)
                if not isinstance(payload, dict):
                    raise NormalizationError("stdin JSON must be an object")
                url, text = payload.get("url"), payload.get("text")
        print(json.dumps(process(url, text), ensure_ascii=False, sort_keys=True))
    except (NormalizationError, json.JSONDecodeError) as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
