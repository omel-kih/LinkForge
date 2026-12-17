<div align="center">

# 🔗 LinkForge

**Point it at a URL. Get back a clear picture of the page.**

Metadata · Open Graph · SEO audit · structured data · technology fingerprints

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-0-22C55E?style=for-the-badge)
![License](https://img.shields.io/badge/license-MIT-0E7490?style=for-the-badge)

</div>

---

## What it does

LinkForge fetches a web page and turns it into a structured report:

| Area | What you get |
|:--|:--|
| **Metadata** | Title, description, language, canonical URL, favicon |
| **Social previews** | Open Graph and Twitter Card tags, resolved preview image URL |
| **SEO audit** | 9 explainable checks and a 0-100 score (title/description length, single `<h1>`, viewport, canonical, alt text, JSON-LD...) |
| **Structure** | Heading outline, internal vs external links, image and script counts |
| **Structured data** | Parsed JSON-LD blocks |
| **Tech stack** | Fingerprints from markup and HTTP headers (WordPress, Shopify, Next.js, Cloudflare, nginx, analytics...) |
| **HTTP** | Status code, response time, size, server header |

No third-party packages: it runs on the Python standard library alone.

## Quick start

```bash
git clone https://github.com/omel-kih/LinkForge.git
cd LinkForge

python -m linkforge https://example.com
```

Or install the `linkforge` command:

```bash
pip install .
linkforge https://example.com
```

### Example output

<sub>Generated from the bundled test fixture, `tests/fixture.html`.</sub>

```text
LinkForge report for https://bakery.example/
============================================================
Title        : Example Bakery - Fresh Bread Daily
Description  : Family-run bakery serving fresh sourdough, pastries and coffee...
Language     : en
Canonical    : https://bakery.example/
Technologies : Google Tag Manager, WordPress
Links        : 2 internal / 1 external
Images       : 2 (1 without alt)

SEO score: 89/100
------------------------------------------------------------
  [PASS] Title length is good (34 chars)
  [PASS] Meta description length is good (98 chars)
  [PASS] Exactly one <h1>
  [FAIL] 1 image(s) are missing alt text
  ...
```

### Options

```text
linkforge TARGET [--json] [--file] [--timeout SECONDS]

--json      print the full report as JSON (pipe it into jq, a database, a dashboard...)
--file      analyze a local .html file instead of fetching a URL
--timeout   request timeout in seconds (default: 10)
```

### Use it as a library

```python
from linkforge import analyze_url

report = analyze_url("https://example.com")
print(report["seo"]["score"], report["technologies"])
```

## How it works

```mermaid
flowchart LR
    A[URL] --> B[Fetch<br/>urllib, 5 MB cap]
    B --> C[PageParser<br/>single pass over the HTML]
    C --> D[SEO audit]
    C --> E[Tech fingerprints]
    C --> F[Metadata, links, JSON-LD]
    D --> G[Report<br/>text or JSON]
    E --> G
    F --> G
```

```text
linkforge/
├── analyzer.py   # fetch + assemble the report
├── parser.py     # tolerant HTML parser built on html.parser
├── seo.py        # explainable SEO checks and scoring
├── tech.py       # technology signatures
└── cli.py        # command line interface
tests/            # unittest suite with an HTML fixture
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- [ ] Screenshots via an optional headless-browser extra
- [ ] Crawl mode (follow internal links, audit a whole site)
- [ ] `robots.txt` and `sitemap.xml` checks
- [ ] More technology signatures
- [ ] HTML report export

## Responsible use

LinkForge identifies itself with its own `User-Agent` and fetches one page per run. Only analyze sites you are allowed to, and respect each site's terms and `robots.txt`.

## License

MIT, see [LICENSE](LICENSE).
