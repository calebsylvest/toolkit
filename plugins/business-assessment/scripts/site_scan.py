#!/usr/bin/env python3
"""Read-only scan of a public website (standard library only).

Usage:
  python3 -I site_scan.py <url> [--pages N] [--out <file.json>] [--text-dir <folder>] [--delay SECONDS]

What it does, politely and without logging in or submitting anything:
  - fetches the start page, robots.txt and the sitemap (if any)
  - fetches up to N same-site pages (default 15), sitemap first, then links
  - records per page: status, time, bytes, title, meta description, canonical,
    robots meta, viewport, lang, h1/h2, word count, images and missing alt,
    links (internal, external, tel:, mailto:, social), forms (fields only,
    never submitted), JSON-LD types, Open Graph tags, analytics and tag hints
  - guesses the tech stack from headers, generator meta and script hosts

It prints a short Markdown summary and, with --out, writes the full JSON.
It never follows forms, never sends POST requests and skips paths robots.txt
disallows for all user agents.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser

UA = "Mozilla/5.0 (compatible; site-assessment/0.1; read-only)"
TIMEOUT = 20
MAX_BYTES = 6_000_000

SOCIAL_HOSTS = {
    "facebook.com": "Facebook", "instagram.com": "Instagram", "linkedin.com": "LinkedIn",
    "x.com": "X", "twitter.com": "X", "youtube.com": "YouTube", "tiktok.com": "TikTok",
    "pinterest.com": "Pinterest", "yelp.com": "Yelp", "nextdoor.com": "Nextdoor",
    "google.com/maps": "Google Maps", "g.page": "Google Business Profile",
    "maps.app.goo.gl": "Google Maps", "bbb.org": "BBB",
}

# (pattern in HTML or header text, label)
TECH_HINTS = [
    (r"wixstatic\.com|parastorage\.com|x-wix-", "Wix"),
    (r"squarespace\.com|static1\.squarespace", "Squarespace"),
    (r"wp-content|wp-includes|wp-json", "WordPress"),
    (r"cdn\.shopify\.com|myshopify\.com", "Shopify"),
    (r"webflow\.(com|io)|wf-page", "Webflow"),
    (r"godaddy|img1\.wsimg\.com", "GoDaddy Website Builder"),
    (r"weebly\.com|editmysite\.com", "Weebly / Square Online"),
    (r"duda(mobile)?\.|dudaone", "Duda"),
    (r"framerusercontent|framer\.com", "Framer"),
    (r"_next/static|__NEXT_DATA__", "Next.js"),
    (r"gatsby", "Gatsby"),
    (r"elementor-|/plugins/elementor", "Elementor"),
    (r"cloudflare", "Cloudflare"),
    (r"googletagmanager\.com/gtm\.js|['\"]GTM-[A-Z0-9]{4,}['\"]", "Google Tag Manager"),
    (r"googletagmanager\.com/gtag/js|['\"]G-[A-Z0-9]{8,12}['\"]", "Google Analytics 4 (gtag)"),
    (r"UA-\d{4,}-\d+", "Universal Analytics id (retired)"),
    (r"connect\.facebook\.net|fbq\(", "Meta Pixel"),
    (r"googleadservices|AW-\d{6,}", "Google Ads tag"),
    (r"hotjar", "Hotjar"),
    (r"clarity\.ms", "Microsoft Clarity"),
    (r"hubspot|hs-scripts", "HubSpot"),
    (r"mailchimp|list-manage\.com", "Mailchimp"),
    (r"klaviyo", "Klaviyo"),
    (r"calendly", "Calendly"),
    (r"intercom|tawk\.to|livechat|drift\.com|crisp\.chat|tidio", "Chat widget"),
    (r"recaptcha", "reCAPTCHA"),
    (r"stripe\.com|js\.stripe", "Stripe"),
    (r"squareup\.com|square\.site", "Square"),
    (r"paypal\.com/sdk|paypalobjects", "PayPal"),
    (r"jobber|getjobber", "Jobber"),
    (r"housecallpro", "Housecall Pro"),
    (r"servicetitan", "ServiceTitan"),
    (r"podium", "Podium"),
    (r"birdeye", "Birdeye"),
    (r"elfsight", "Elfsight widgets"),
    (r"trustindex|reviews\.io|trustpilot", "Review widget"),
    (r"youtube\.com/embed|youtube-nocookie", "YouTube embed"),
    (r"google\.com/maps/embed|maps\.googleapis", "Google Maps embed"),
]


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._in = []
        self.meta = {}
        self.links = []
        self.canonical = ""
        self.lang = ""
        self.headings = {"h1": [], "h2": [], "h3": []}
        self._heading = None
        self._heading_text = []
        self.images = 0
        self.images_no_alt = 0
        self.forms = []
        self._form = None
        self.jsonld = []
        self._jsonld = None
        self.scripts = []
        self.text = []
        self.iframes = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        self._in.append(tag)
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "meta":
            key = a.get("name") or a.get("property") or a.get("http-equiv")
            if key:
                self.meta[key.lower()] = a.get("content", "")
        elif tag == "link":
            if "canonical" in a.get("rel", "").lower():
                self.canonical = a.get("href", "")
        elif tag == "a":
            self.links.append(a.get("href", ""))
        elif tag in self.headings:
            self._heading = tag
            self._heading_text = []
        elif tag == "img":
            self.images += 1
            if not a.get("alt", "").strip():
                self.images_no_alt += 1
        elif tag == "form":
            self._form = {"action": a.get("action", ""), "method": a.get("method", "get"), "fields": []}
        elif tag in ("input", "select", "textarea") and self._form is not None:
            kind = a.get("type", tag)
            if kind not in ("hidden", "submit", "button"):
                self._form["fields"].append(a.get("name") or a.get("aria-label") or a.get("placeholder") or kind)
        elif tag == "script":
            if a.get("type", "") == "application/ld+json":
                self._jsonld = []
            if a.get("src"):
                self.scripts.append(a["src"])
        elif tag == "iframe":
            self.iframes.append(a.get("src", ""))

    def handle_endtag(self, tag):
        if self._in and self._in[-1] == tag:
            self._in.pop()
        if tag == self._heading:
            text = " ".join("".join(self._heading_text).split())
            if text:
                self.headings[tag].append(text[:160])
            self._heading = None
        elif tag == "form" and self._form is not None:
            self.forms.append(self._form)
            self._form = None
        elif tag == "script" and self._jsonld is not None:
            raw = "".join(self._jsonld)
            self._jsonld = None
            try:
                data = json.loads(raw)
            except ValueError:
                return
            self.jsonld.extend(ld_types(data))

    def handle_data(self, data):
        current = self._in[-1] if self._in else ""
        if current == "title":
            self.title += data
        if self._jsonld is not None:
            self._jsonld.append(data)
            return
        if self._heading:
            self._heading_text.append(data)
        if current not in ("script", "style", "noscript", "template"):
            self.text.append(data)


def ld_types(data):
    found = []
    if isinstance(data, list):
        for item in data:
            found.extend(ld_types(item))
    elif isinstance(data, dict):
        t = data.get("@type")
        if isinstance(t, list):
            found.extend(str(x) for x in t)
        elif t:
            found.append(str(t))
        for key in ("@graph", "mainEntity", "itemListElement"):
            if key in data:
                found.extend(ld_types(data[key]))
    return found


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = resp.read(MAX_BYTES)
            return {
                "url": url, "final_url": resp.geturl(), "status": resp.status,
                "headers": {k.lower(): v for k, v in resp.headers.items()},
                "body": body.decode(resp.headers.get_content_charset() or "utf-8", "replace"),
                "bytes": len(body), "seconds": round(time.time() - start, 2),
            }
    except urllib.error.HTTPError as exc:
        return {"url": url, "final_url": url, "status": exc.code, "headers": {}, "body": "",
                "bytes": 0, "seconds": round(time.time() - start, 2)}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"url": url, "final_url": url, "status": 0, "error": str(exc), "headers": {},
                "body": "", "bytes": 0, "seconds": round(time.time() - start, 2)}


def same_site(url, host):
    h = urllib.parse.urlparse(url).netloc.lower()
    return h == host or h == "www." + host or "www." + h == host


def analyse(page, host):
    p = PageParser()
    try:
        p.feed(page["body"])
    except Exception as exc:  # malformed HTML should not stop the scan
        page["parse_error"] = str(exc)
    base = page["final_url"]
    internal, external, tel, mail, social = set(), set(), set(), set(), {}
    for href in p.links:
        href = href.strip()
        if not href or href.startswith("#") or href.startswith("javascript:"):
            continue
        if href.startswith("tel:"):
            tel.add(href[4:])
            continue
        if href.startswith("mailto:"):
            mail.add(href[7:].split("?")[0])
            continue
        absolute = urllib.parse.urljoin(base, href).split("#")[0]
        if same_site(absolute, host):
            internal.add(absolute)
        else:
            external.add(absolute)
            parsed = urllib.parse.urlparse(absolute)
            where = parsed.netloc.lower().removeprefix("www.").removeprefix("m.") + parsed.path
            for needle, label in SOCIAL_HOSTS.items():
                if where == needle or where.startswith(needle + "/") or where.startswith(needle + "?"):
                    social.setdefault(label, absolute)
    words = len(" ".join(p.text).split())
    blob = page["body"] + " " + " ".join(f"{k}: {v}" for k, v in page["headers"].items())
    tech = sorted({label for pattern, label in TECH_HINTS if re.search(pattern, blob, re.I)})
    if p.meta.get("generator"):
        tech.append("generator: " + p.meta["generator"])
    return {
        "url": page["url"], "final_url": page["final_url"], "status": page["status"],
        "seconds": page["seconds"], "bytes": page["bytes"],
        "title": " ".join(p.title.split()), "title_length": len(" ".join(p.title.split())),
        "meta_description": p.meta.get("description", ""),
        "meta_description_length": len(p.meta.get("description", "")),
        "canonical": p.canonical, "robots_meta": p.meta.get("robots", ""),
        "viewport": p.meta.get("viewport", ""), "lang": p.lang,
        "og": {k: v for k, v in p.meta.items() if k.startswith("og:")},
        "h1": p.headings["h1"], "h2": p.headings["h2"][:15], "words": words,
        "images": p.images, "images_missing_alt": p.images_no_alt,
        "internal_links": sorted(internal), "external_links": sorted(external)[:60],
        "tel_links": sorted(tel), "mailto_links": sorted(mail), "social": social,
        "forms": p.forms, "jsonld_types": sorted(set(p.jsonld)),
        "iframes": [i for i in p.iframes if i][:10], "script_count": len(p.scripts),
        "tech": tech,
        "_text": "\n".join(line for line in (" ".join(t.split()) for t in p.text) if line),
    }


def sitemap_urls(start, robots_text, host, limit=300):
    candidates = re.findall(r"(?im)^sitemap:\s*(\S+)", robots_text) or [urllib.parse.urljoin(start, "/sitemap.xml")]
    seen, urls = set(), []
    queue = list(candidates)
    while queue and len(urls) < limit and len(seen) < 25:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        res = fetch(sm)
        if res["status"] != 200:
            continue
        for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", res["body"]):
            loc = loc.replace("&amp;", "&")
            if loc.endswith(".xml"):
                queue.append(loc)
            elif same_site(loc, host):
                urls.append(loc)
    return candidates, urls


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--pages", type=int, default=15)
    ap.add_argument("--out")
    ap.add_argument("--delay", type=float, default=1.0)
    ap.add_argument("--text-dir", help="existing folder to write each page's visible text into")
    args = ap.parse_args()

    start = args.url if "://" in args.url else "https://" + args.url
    host = urllib.parse.urlparse(start).netloc.lower()
    origin = f"{urllib.parse.urlparse(start).scheme}://{host}"

    robots = fetch(origin + "/robots.txt")
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(robots["body"].splitlines() if robots["status"] == 200 else [])
    sitemaps, sm_urls = sitemap_urls(start, robots["body"] if robots["status"] == 200 else "", host)

    http_check = fetch("http://" + host + "/")
    queue, seen, pages = [start] + sm_urls, set(), []
    while queue and len(pages) < args.pages:
        url = queue.pop(0)
        key = url.rstrip("/")
        if key in seen:
            continue
        seen.add(key)
        if robots["status"] == 200 and not rp.can_fetch("*", url):
            continue
        res = fetch(url)
        info = analyse(res, host)
        pages.append(info)
        for link in info["internal_links"]:
            if link.rstrip("/") not in seen and not re.search(r"\.(pdf|jpe?g|png|gif|webp|zip|docx?)$", link, re.I):
                queue.append(link)
        time.sleep(args.delay)

    home = pages[0] if pages else {}
    report = {
        "start_url": start, "host": host,
        "fetched": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "http_redirects_to": http_check.get("final_url"), "http_status": http_check.get("status"),
        "server_headers": {k: v for k, v in (fetch(start)["headers"]).items()
                           if k in ("server", "x-powered-by", "strict-transport-security",
                                    "content-security-policy", "cache-control", "x-wix-request-id")},
        "robots_status": robots["status"], "robots_txt": robots["body"][:3000],
        "sitemaps": sitemaps, "sitemap_url_count": len(sm_urls), "sitemap_urls": sm_urls[:200],
        "pages": pages,
    }

    for i, pg in enumerate(pages):
        text = pg.pop("_text", "")
        if args.text_dir:
            slug = re.sub(r"[^a-z0-9]+", "-", urllib.parse.urlparse(pg["final_url"]).path.lower()).strip("-") or "home"
            with open(os.path.join(args.text_dir, f"{i:02d}-{slug}.txt"), "w", encoding="utf-8") as fh:
                fh.write(pg["final_url"] + "\n\n" + text + "\n")

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)

    print(f"# Site scan: {start}\n")
    print(f"- Fetched {len(pages)} page(s); sitemap lists {len(sm_urls)} URL(s); robots.txt status {robots['status']}")
    print(f"- http:// goes to {report['http_redirects_to']} (status {report['http_status']})")
    print(f"- Tech hints (home): {', '.join(home.get('tech', [])) or 'none found'}")
    print(f"- Social links: {', '.join(home.get('social', {}).keys()) or 'none'}")
    print(f"- Phone links: {', '.join(home.get('tel_links', [])) or 'none'}; email links: {', '.join(home.get('mailto_links', [])) or 'none'}")
    print(f"- Structured data (home): {', '.join(home.get('jsonld_types', [])) or 'none'}")
    print()
    print("| Page | Status | s | KB | Title (len) | Desc len | H1s | Words | Img no alt | Forms |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for pg in pages:
        path = urllib.parse.urlparse(pg["final_url"]).path or "/"
        print(f"| {path} | {pg['status']} | {pg['seconds']} | {pg['bytes'] // 1024} | "
              f"{pg['title'][:50]} ({pg['title_length']}) | {pg['meta_description_length']} | "
              f"{len(pg['h1'])} | {pg['words']} | {pg['images_missing_alt']}/{pg['images']} | {len(pg['forms'])} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
