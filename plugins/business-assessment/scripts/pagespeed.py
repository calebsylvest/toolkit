#!/usr/bin/env python3
"""Run Google PageSpeed Insights on a public URL (standard library only).

Usage:
  python3 -I pagespeed.py <url> [--strategy mobile|desktop] [--out <file.json>]

Uses the public PageSpeed Insights v5 endpoint without an API key. Keyless
calls are rate-limited; on HTTP 429 wait a minute and try again, or fall back
to running Lighthouse locally (`npx lighthouse <url>`) if the project allows it.
It never needs or reads a key: if the environment variable PSI_API_KEY is set,
it is passed through, otherwise nothing is sent but the URL.

Prints the four Lighthouse category scores, the lab metrics, the Chrome UX
Report field data when Google has enough traffic for the URL or origin, and
the failing audits with the largest estimated savings.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
CATEGORIES = ("performance", "accessibility", "best-practices", "seo")
LAB = ("first-contentful-paint", "largest-contentful-paint", "total-blocking-time",
       "cumulative-layout-shift", "speed-index", "interactive")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--strategy", default="mobile", choices=("mobile", "desktop"))
    ap.add_argument("--out")
    args = ap.parse_args()

    params = [("url", args.url), ("strategy", args.strategy)] + [("category", c) for c in CATEGORIES]
    if os.environ.get("PSI_API_KEY"):
        params.append(("key", os.environ["PSI_API_KEY"]))
    req = urllib.request.Request(ENDPOINT + "?" + urllib.parse.urlencode(params),
                                 headers={"User-Agent": "site-assessment/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as exc:
        print(f"PageSpeed Insights returned HTTP {exc.code}. 429 means rate-limited: wait and retry.")
        return 1
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"PageSpeed Insights failed: {exc}")
        return 1

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(data, fh)

    lh = data.get("lighthouseResult", {})
    cats = lh.get("categories", {})
    audits = lh.get("audits", {})
    print(f"# PageSpeed Insights ({args.strategy}): {args.url}\n")
    print("| Category | Score |\n|---|---|")
    for c in CATEGORIES:
        score = cats.get(c, {}).get("score")
        print(f"| {c} | {'n/a' if score is None else round(score * 100)} |")

    print("\n## Lab metrics\n")
    for key in LAB:
        a = audits.get(key, {})
        if a:
            print(f"- {a.get('title', key)}: {a.get('displayValue', 'n/a')}")

    for label, block in (("URL", data.get("loadingExperience")), ("Origin", data.get("originLoadingExperience"))):
        metrics = (block or {}).get("metrics")
        print(f"\n## Field data ({label}, Chrome UX Report)\n")
        if not metrics:
            print("- Not enough real-user traffic for field data.")
            continue
        print(f"- Overall: {block.get('overall_category', 'n/a')}")
        for name, m in metrics.items():
            print(f"- {name}: p75 {m.get('percentile')} ({m.get('category')})")

    failing = []
    for key, a in audits.items():
        score = a.get("score")
        if score is None or score >= 0.9 or a.get("scoreDisplayMode") in ("notApplicable", "informative", "manual"):
            continue
        savings = (a.get("details") or {}).get("overallSavingsMs") or 0
        failing.append((savings, a.get("title", key), a.get("displayValue", "")))
    failing.sort(reverse=True)
    print("\n## Failing audits (largest estimated savings first)\n")
    for savings, title, value in failing[:20]:
        extra = f" (~{int(savings)} ms)" if savings else ""
        print(f"- {title}{extra}{': ' + value if value else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
