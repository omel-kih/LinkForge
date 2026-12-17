"""Lightweight technology fingerprinting from markup and HTTP headers."""

# (name, where, needle) - needle is matched case-insensitively
SIGNATURES = [
    ("WordPress", "html", "/wp-content/"),
    ("Shopify", "html", "cdn.shopify.com"),
    ("Wix", "html", "static.wixstatic.com"),
    ("Squarespace", "html", "squarespace.com"),
    ("Webflow", "html", "webflow.com"),
    ("Next.js", "html", "/_next/"),
    ("Nuxt", "html", "/_nuxt/"),
    ("Gatsby", "html", "___gatsby"),
    ("React", "html", "data-reactroot"),
    ("Vue.js", "html", "data-v-"),
    ("Angular", "html", "ng-version"),
    ("Bootstrap", "html", "bootstrap"),
    ("Tailwind CSS", "html", "tailwind"),
    ("jQuery", "html", "jquery"),
    ("Google Analytics", "html", "google-analytics.com"),
    ("Google Tag Manager", "html", "googletagmanager.com"),
    ("Meta Pixel", "html", "connect.facebook.net"),
    ("Cloudflare", "header:server", "cloudflare"),
    ("nginx", "header:server", "nginx"),
    ("Apache", "header:server", "apache"),
    ("Vercel", "header:server", "vercel"),
    ("Netlify", "header:server", "netlify"),
    ("PHP", "header:x-powered-by", "php"),
    ("Express", "header:x-powered-by", "express"),
    ("ASP.NET", "header:x-powered-by", "asp.net"),
]


def detect(html, headers=None, generator=None):
    headers = {k.lower(): str(v).lower() for k, v in (headers or {}).items()}
    html_l = html.lower()
    found = []
    for name, where, needle in SIGNATURES:
        haystack = html_l if where == "html" else headers.get(where.split(":", 1)[1], "")
        if needle in haystack and name not in found:
            found.append(name)
    if generator and not any(generator.lower().startswith(f.lower()) for f in found):
        found.append(generator)
    return sorted(found)
