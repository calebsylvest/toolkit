---
name: assess
description: Assess a small business from public sources, starting from its website URL. Checks the site (speed, SEO, mobile, accessibility basics, conversion paths, tech stack), the business (offer, reviews, Business Profile, social), competitors, local market and visible tools, scores each area on a 1-5 level scale, and writes a Markdown report (optionally HTML) with findings, gaps, ranked ideas, quick wins, proposal inputs and client-call questions. Use when someone wants to size up a prospect or client business before a call or proposal. Never contacts anyone or submits forms.
argument-hint: "<url> [output folder] [--html] [notes about the business]"
---

# Assess a business

Arguments: `$ARGUMENTS`: the business's website URL; optionally an output folder (default: ask in an attended session, or `assessments/<domain>/` under the current repo's gitignored scratch folder in an unattended one), `--html` for an HTML copy, and any notes the requester already has (what they sell, who referred them, what the business asked for).

Read these before starting; they are the method:

- `${CLAUDE_PLUGIN_ROOT}/templates/playbook.md`: sections A to G, the questions, sources and checks.
- `${CLAUDE_PLUGIN_ROOT}/templates/rubric.md`: the 1-5 level scale per area, the overall rule, impact and effort.
- `${CLAUDE_PLUGIN_ROOT}/templates/report-template.md`: the report's shape.
- `${CLAUDE_PLUGIN_ROOT}/templates/follow-ons.md`: documents for after the first call (only if asked).

## Hard rules

- **Public sources only.** Never call, email, message or book with the business, its staff or customers. Never type into or submit a form, start a chat, create an account, log in or buy anything. Opening a menu or dialog to see what it asks is fine.
- **Be polite to the site.** The scan script waits between requests and respects robots.txt. Don't raise its page limit past 50.
- **No paid tools or keys** unless the requester has set them up and said to use them.
- **Label every claim** (seen, inferred, guess) as the playbook says. Never present a guess as a fact, and never put words in quotes that you didn't read.
- **No personal details** about owners or staff beyond the contact details the business itself publishes.
- **Where the report goes is the requester's call.** Reports name a real business and its weaknesses: keep them out of public repos and public pages unless told otherwise.
- **Commands that never prompt:** one plain command per Bash call; scripts are run as files (`python3 -I <script>`, `node <script>`), never inline.

## Steps

1. **Set up.** Make the output folder with an evidence subfolder (`mkdir -p <out>/evidence/text`). Note the date.
2. **Scan the site.**
   - `python3 -I ${CLAUDE_PLUGIN_ROOT}/scripts/site_scan.py <url> --pages 20 --out <out>/evidence/scan.json --text-dir <out>/evidence/text`
   - Read every page's text file in `evidence/text/`. Note copy errors, leftover template text and any other company's name. Search two or three distinctive sentences in quotes on the web to catch copied text.
3. **Check it in a browser.** If Playwright is installed in the working folder (`node_modules/playwright`):
   - `node ${CLAUDE_PLUGIN_ROOT}/scripts/render_check.mjs <url> <key page urls> --throttle --out <out>/evidence/render`
   - Look at every screenshot. If the desktop run shows horizontal overflow, check a common laptop width (1366 px) by eye.
   - Open each main call-to-action (a "get a quote" button, a booking dialog) to list what it asks. Don't type or submit.
   - No Playwright: say so in the report, and rely on PageSpeed Insights and the scan.
4. **Speed.** `python3 -I ${CLAUDE_PLUGIN_ROOT}/scripts/pagespeed.py <url> --out <out>/evidence/psi-mobile.json`. Keyless calls are often refused with HTTP 429: try once more later; if it still fails, use the throttled render check and record that PageSpeed was skipped.
5. **Domain and mail.** `whois <domain>` (creation date only), `dig +short MX <domain>`, `dig +short TXT <domain>`, `dig +short TXT _dmarc.<domain>`.
6. **Search and reputation.** Web searches for: the brand in quotes; the brand plus city; two or three "<service> <city>" phrases; the business on review sites and directories; its social accounts. Look for a Google Business Profile; if you can't see Maps directly, say the profile wasn't checked first-hand. Check whether another business uses the same or a similar name.
7. **Competitors and market.** Find 5 to 10 local competitors by type. Fetch the strongest two or three competitor sites and note what they have that the subject lacks. Look for published prices; build a pricing table only from published numbers with sources. Look up demand signals (population, business counts, trade rules or permits that affect buyers).
8. **Score.** Rate the seven areas with `rubric.md`, one line of evidence each, marking low confidence where evidence was out of reach. Work out the overall level with the rubric's rule.
9. **Ideas.** Turn every gap into an idea, rate impact and effort, rank, and pick the quick wins. Include one "do less first" idea: the cheapest change that might be enough on its own.
10. **Write the report** at `<out>/report.md` from `report-template.md`. Bottom line first. Fill every section or write "not checked" and why. List every source with the date.
11. **HTML (if `--html`).** `python3 -I ${CLAUDE_PLUGIN_ROOT}/scripts/report_html.py <out>/report.md <out>/report.html`. Open it and check it reads well; it carries `noindex` but is only as private as where you put it.
12. **Hand back** in 5 to 8 lines: the overall level and per-area levels, the top five ideas, the quick wins, what was skipped (PageSpeed, Maps, anything blocked), and the report's path.

## Pairs well with

- A **design-system audit** skill, when the business's look matters across site, print and equipment: run it on the same URL and link its findings from section A.
- An **accessibility audit** skill for a full WCAG pass.
- The `seo` plugin's skills once work starts on the site itself.
- `follow-ons.md` for the research brief, facts file, options, call sheet, proposal and workflow maps after the first call.
