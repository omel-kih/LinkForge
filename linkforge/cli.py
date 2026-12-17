"""Command line interface: `linkforge https://example.com`."""

import argparse
import json
import sys
import urllib.error

from . import __version__
from .analyzer import analyze_html, analyze_url


def render_text(r):
    seo = r["seo"]
    lines = [
        f"LinkForge report for {r['url'] or '(local file)'}",
        "=" * 60,
        f"Title        : {r['title'] or '-'}",
        f"Description  : {r['description'] or '-'}",
        f"Language     : {r['language'] or '-'}",
        f"Canonical    : {r['canonical'] or '-'}",
        f"Preview image: {r['preview_image'] or '-'}",
        f"Technologies : {', '.join(r['technologies']) or '-'}",
        f"Links        : {r['links']['internal']} internal / {r['links']['external']} external",
        f"Images       : {r['images']['total']} ({r['images']['missing_alt']} without alt)",
    ]
    if "http" in r:
        h = r["http"]
        lines.append(f"HTTP         : {h['status']} in {h['elapsed_ms']} ms, {h['bytes']} bytes")
    lines += ["", f"SEO score: {seo['score']}/100", "-" * 60]
    for c in seo["checks"].values():
        lines.append(f"  [{'PASS' if c['ok'] else 'FAIL'}] {c['message']}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="linkforge", description="Extract metadata, SEO and tech insights from a URL.")
    ap.add_argument("target", help="URL to analyze (or a local .html file with --file)")
    ap.add_argument("--file", action="store_true", help="treat target as a local HTML file")
    ap.add_argument("--json", action="store_true", help="print the full report as JSON")
    ap.add_argument("--timeout", type=int, default=10, help="request timeout in seconds (default 10)")
    ap.add_argument("--version", action="version", version=f"linkforge {__version__}")
    args = ap.parse_args(argv)

    try:
        if args.file:
            with open(args.target, encoding="utf-8", errors="replace") as fh:
                report = analyze_html(fh.read())
        else:
            report = analyze_url(args.target, timeout=args.timeout)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        print(f"linkforge: error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(report, indent=2) if args.json else render_text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
