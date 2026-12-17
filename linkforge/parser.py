"""Tolerant HTML parsing: collects everything LinkForge needs in one pass."""

from html.parser import HTMLParser
from urllib.parse import urljoin


class PageParser(HTMLParser):
    def __init__(self, base_url=""):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.title = ""
        self.lang = None
        self.meta = {}        # name -> content
        self.og = {}          # og:* -> content
        self.twitter = {}     # twitter:* -> content
        self.links = []       # (rel, href)
        self.headings = []    # (level, text)
        self.images = []      # (src, alt)
        self.anchors = []     # href
        self.scripts = []     # src
        self.stylesheets = []
        self.json_ld = []     # raw JSON strings
        self.has_viewport = False
        self._stack = []
        self._buf = []

    # -- helpers ------------------------------------------------------
    def _abs(self, url):
        return urljoin(self.base_url, url) if url else url

    # -- HTMLParser hooks ---------------------------------------------
    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang") or None
        elif tag == "meta":
            key = (a.get("property") or a.get("name") or "").lower()
            content = a.get("content", "")
            if key.startswith("og:"):
                self.og[key] = content
            elif key.startswith("twitter:"):
                self.twitter[key] = content
            elif key:
                self.meta[key] = content
                if key == "viewport":
                    self.has_viewport = True
        elif tag == "link":
            rel = a.get("rel", "").lower()
            href = self._abs(a.get("href", ""))
            self.links.append((rel, href))
            if "stylesheet" in rel:
                self.stylesheets.append(href)
        elif tag == "img":
            self.images.append((self._abs(a.get("src", "")), a.get("alt")))
        elif tag == "a" and a.get("href"):
            self.anchors.append(self._abs(a["href"]))
        elif tag == "script":
            if a.get("src"):
                self.scripts.append(self._abs(a["src"]))
            self._stack.append(("script", a.get("type", "")))
            self._buf = []
            return
        if tag in ("title", "h1", "h2", "h3", "h4", "h5", "h6"):
            self._stack.append((tag, ""))
            self._buf = []

    def handle_data(self, data):
        if self._stack:
            self._buf.append(data)

    def handle_endtag(self, tag):
        if not self._stack or self._stack[-1][0] != tag:
            return
        _, kind = self._stack.pop()
        text = " ".join("".join(self._buf).split())
        self._buf = []
        if tag == "title" and not self.title:
            self.title = text
        elif tag == "script":
            if kind == "application/ld+json" and text:
                self.json_ld.append(text)
        elif tag.startswith("h") and len(tag) == 2:
            self.headings.append((int(tag[1]), text))
