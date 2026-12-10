# business-assessment

Size up a small business from public sources before a first call or proposal, and turn what you find into ranked ideas, proposal inputs and questions for the call.

```
/business-assessment:assess <url> [output folder] [--html] [notes]
```

It checks the website (speed, on-page SEO, mobile and laptop layouts, accessibility basics, conversion paths, tech stack), the business (offer, reviews, Business Profile, social), local competitors and market, and the tools and operations you can see from outside. It scores seven areas on a 1-5 level scale, then writes a Markdown report (and optionally a self-contained HTML copy): bottom line, levels, findings, gaps, ideas ranked by impact and effort, quick wins, a rough business estimate, proposal inputs, client-call questions, what to ask the client for, unknowns and sources.

**Public sources only.** It never contacts the business, never submits forms, never logs in and never uses paid tools unless you've set them up. Every claim is labelled seen, inferred or guess.

## What's inside

```
business-assessment/
├── skills/assess/SKILL.md        ← /business-assessment:assess
├── templates/
│   ├── playbook.md               ← sections A–G: questions, sources, checks
│   ├── rubric.md                 ← the 1–5 level scale, overall rule, impact and effort
│   ├── report-template.md        ← the report's shape
│   ├── follow-ons.md             ← brief, facts file, SEO check, options, call sheet, proposal
│   └── workflow-map.html         ← a simple today/after workflow diagram to copy
└── scripts/
    ├── site_scan.py              ← polite crawl + on-page and tech signals (stdlib Python)
    ├── render_check.mjs          ← real-browser check on mobile and desktop (needs Playwright)
    ├── pagespeed.py              ← PageSpeed Insights, keyless (stdlib Python)
    └── report_html.py            ← report.md to a self-contained report.html (stdlib Python)
```

## The level scale

| Level | Name | In one line |
|---|---|---|
| 1 | Missing | Not there, or broken in a way that loses customers. |
| 2 | Basic | Exists, but thin, generic or with visible errors. |
| 3 | Working | Does the job; matches a typical local competitor. |
| 4 | Strong | Clearly better than most local competitors; measured. |
| 5 | Leading | Sets the local standard. |

Areas: website experience, conversion paths, search and local visibility, reputation and social proof, offer and pricing, competitive position and market, operations and tools. The overall level is capped one above the weakest of the first three: a business can't be much stronger than the weakest link between being found and being contacted. Details in [templates/rubric.md](templates/rubric.md).

## Requirements

- Python 3.9+ (standard library only).
- Optional: [Playwright](https://playwright.dev) installed in the working folder (`npm install -D playwright` and its Chromium) for `render_check.mjs`. Without it, the skill relies on the scan and PageSpeed Insights.
- Optional: web search in your Claude Code session, for the search, reputation and competitor sections.
- PageSpeed Insights works without a key but is often rate-limited. If you have your own key, set `PSI_API_KEY` in your environment; the script never asks for one.

## Use it well

- **Keep reports private.** A report names a real business and its weak spots. Save it somewhere private (a private repo, a gitignored folder), not in a public repo or page.
- **Pair it** with a design-system audit when the business's look matters across site, print and equipment, with an accessibility audit for a full WCAG pass, and with the `seo` plugin once work starts.
- **After the first call,** use [templates/follow-ons.md](templates/follow-ons.md) for the research brief, facts file, options (always with a "do less first" path), call sheet and proposal.

## Limits

- Lab speed numbers come from one load on one machine; treat them as a signal. Field data (Chrome UX Report) only exists for sites with enough traffic.
- Site builders often render forms and analytics tags in the browser, so the HTML scan can miss them; the browser check catches most forms, and "no analytics seen" is reported as not seen, not absent.
- Google Maps and Business Profile details may not be reachable from an agent session; the report says when they weren't checked first-hand.
- Search results vary by location and person; rankings in the report are a snapshot.
