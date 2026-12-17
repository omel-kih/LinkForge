"""Turns a URL (or raw HTML) into a structured report."""

import time
import urllib.error
import urllib.request
from urllib.parse import urljoin, urlparse

from .parser import PageParser
from .seo import audit, parse_json_ld
from .tech import detect

USER_AGENT = "LinkForge/0.1 (+https://github.com/omel-kih/LinkForge)"
MAX_BYTES = 5 * 1024 * 1024


def fetch(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,*/*"})
    start = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read(MAX_BYTES)
        charset = resp.headers.get_content_charset() or "utf-8"
        return {
            "final_url": resp.geturl(),
            "status": resp.status,
            "headers": dict(resp.headers.items()),
            "html": raw.decode(charset, errors="replace"),
            "elapsed_ms": round((time.monotonic() - start) * 1000),
            "bytes": len(raw),
        }


def analyze_html(html, url="", headers=None):
    p = PageParser(base_url=url)
    p.feed(html)
    p.close()
    score, checks = audit(p)
    host = urlparse(url).netloc
    anchors = set(p.anchors)
    internal = sorted(a for a in anchors if host and urlparse(a).netloc == host)
    external = sorted(a for a in anchors if a.startswith("http") and a not in internal)
    og_image = p.og.get("og:image") or p.twitter.get("twitter:image")
    if og_image:
        og_image = urljoin(url, og_image)
    return {
        "url": url,
        "title": p.title,
        "description": p.meta.get("description", ""),
        "language": p.lang,
        "canonical": next((h for rel, h in p.links if rel == "canonical"), None),
        "favicon": next((h for rel, h in p.links if "icon" in rel), None),
        "open_graph": p.og,
        "twitter_card": p.twitter,
        "preview_image": og_image,
        "headings": [{"level": l, "text": t} for l, t in p.headings],
        "links": {"internal": len(internal), "external": len(external)},
        "images": {"total": len(p.images), "missing_alt": sum(1 for _, a in p.images if not a)},
        "scripts": len(p.scripts),
        "stylesheets": len(p.stylesheets),
        "structured_data": parse_json_ld(p.json_ld),
        "technologies": detect(html, headers, p.meta.get("generator")),
        "seo": {"score": score, "checks": checks},
    }


def analyze_url(url, timeout=10):
    if "://" not in url:
        url = "https://" + url
    page = fetch(url, timeout=timeout)
    report = analyze_html(page["html"], page["final_url"], page["headers"])
    report["http"] = {
        "status": page["status"],
        "elapsed_ms": page["elapsed_ms"],
        "bytes": page["bytes"],
        "server": page["headers"].get("Server"),
    }
    return report
