# seo

Three on-page SEO skills for a site repo. Each edits files in place and ends with a short report. None needs a paid service, an API key or a network call.

| Skill | Use when | Does |
|---|---|---|
| `/seo:seo-title-optimization` | titles, title tags, SERP titles, CTR or truncation | Rewrites frontmatter titles (and, when asked, H1, meta description or slug) against search intent and a 40-55 character target. Bulk work returns a before/after table. |
| `/seo:internal-linking` | orphan pages, internal links, a blog that gets traffic but no enquiries | Builds the internal link graph with a read-only Node script, finds key pages with fewer than 3 contextual inbound links, adds 2-4 body links and 1 callout to each source post, checks hubs and breadcrumbs, and writes `seo/internal-links-report.md` with before and after counts. |
| `/seo:unslop-seo` | cleaning an AI-drafted post or page, or structuring it for answer engines | Three phases in order: ground every claim in the site's own pages (or mark `[NEEDS FACT]`), put the direct answer in the first 40 words with question headings, then strip a 20-point table of AI tells. A check script must print 0 hits. |

The skills assume a static-site or framework repo (Astro, Next.js or plain Markdown content folders). Key pages default to a portfolio's `/work`, `/case-studies`, `/services` and `/contact`; the product-site set (`/pricing`, `/use-cases`, `/vs`, `/tools` and so on) is the alternative. Pass the set you want with `--money=`.

## Scripts

Each skill copies its script into the site repo's `scripts/` and runs it there with one plain command, no pipes or redirects:

| Script | Skill | What it does |
|---|---|---|
| `skills/internal-linking/scripts/internal-link-graph.mjs` | internal-linking | Reads `app/`, `pages/`, `content/`, `src/` and `components/` and prints the link graph as JSON (or writes it with `--out=<file>`). Layouts, nav, header and footer files count as sitewide, not contextual. Flags: `--site=`, `--money=`, `--out=`. |
| `skills/internal-linking/scripts/money-link-position.mjs` | internal-linking | For each post, where the first link to a key page sits in the body. PASS if in the upper 40%. Exits non-zero on any FAIL. |
| `skills/unslop-seo/scripts/slop_check.py` | unslop-seo | Prints every line that hits rows 1-8, 10, 14, 17, 18 and part of 19 of the slop table, skipping fenced code. Exits non-zero on any hit. `--allow=<rule>[,<rule>]` permits rules the project's house style keeps (e.g. `--allow=curly-quotes,em-dash`); `--list-rules` and `--help` list the rule slugs. |

All three only read files, except `--out=`, which writes the one file you name.

## Next to other writing skills

`unslop-seo` overlaps a general writing-cleanup skill (one that strips AI tells from any prose) in its phase 3. What it adds is specific to web pages: grounding claims in the site's own pages, the answer-engine structure in phase 2, and a mechanical check. If the site has a house style or voice guide, that wins where it conflicts with the slop table.

## Changelog

- **0.1.1:** `slop_check.py` takes `--allow=<rule>[,<rule>]` (named rules such as `curly-quotes` and `em-dash`, or any rule by slug; see `--list-rules`) so a project whose house style keeps curly quotes or the occasional em dash can pass the check. Default output and exit codes are unchanged. `unslop-seo` says the quote and dash rows yield to house style and to run the script with the matching `--allow` flags.
- **0.1.0:** first release: `seo-title-optimization`, `internal-linking` and `unslop-seo`.

## Source and attribution

Adapted from [Illyism/seo-skills](https://github.com/Illyism/seo-skills) by Ilias Ism (Illyism), pinned at commit [`88b0052`](https://github.com/Illyism/seo-skills/tree/88b0052369cecca1bb2edac5d917c598e4e78363) (`plugin.json` 1.3.0):

| Skill here | Upstream path |
|---|---|
| `seo-title-optimization` | `seo/seo-title-optimization/SKILL.md` |
| `internal-linking` | `seo/internal-linking/SKILL.md` and `scripts/internal-link-graph.mjs` |
| `unslop-seo` | `content/unslop-seo/SKILL.md` |

Upstream declares MIT in its `plugin.json` and README; the repository has no LICENSE file. The MIT terms are in [UPSTREAM-LICENSE.md](UPSTREAM-LICENSE.md). The files were reviewed and cleaned before adoption (internal library commit `4039c9b`), then packaged here. Each `SKILL.md` records its source in `metadata.adapted_from`. Install from this plugin only; don't pull the live upstream repo (for example with `npx skills add`), which would bring back what was removed.

## Changes from upstream

**All three**

- The upstream `metadata.author` and `metadata.source` (links to the vendor's catalog) are replaced by `adapted_from` (repo, commit, author, license as declared) and `adapted`. Versions are `1.0.0-toolkit.1`.
- Packaged as plain copies in this plugin.

**seo-title-optimization**

- The original had no vendor plug or tool dependency. Dropped the "Semrush-style" label on the post patterns.
- Step 3 names the data it can use without a paid service (a web search, or a Search Console export the user supplies) and says to work from the page alone when there is none.
- Added case-study and portfolio page types, `Work` as a useless title, and an Astro note (check the layout's `<title>` and site-name suffix).

**internal-linking**

- Removed the "Next lever" section: a backlinks-service plug that linked to a remote instructions file on the vendor's site.
- Removed Ahrefs as a traffic input (paid). Search Console only.
- Removed the dependency on a brand fact file, a pages index and "route-fact" state from a companion skill that wasn't adopted. Numbers in callouts must come from a page on the site, or are left out.
- Replaced the inline `node -e` check with `scripts/money-link-position.mjs`, and dropped the vendor's first-person audit claim.
- The graph script counts Astro layouts and `.astro` nav, header and footer files as sitewide, and takes `--money=` and `--site=` flags (the `MONEY` and `SITE` env vars still work), so key pages can be a portfolio's instead of the SaaS defaults. Still read-only.
- The Next.js `ProductCallout` component became an Astro `Callout` example. Examples and the decision tree are rewritten for a portfolio (case studies, services), with the product-site routes kept as the alternative.

**unslop-seo**

- Removed the closing plug for an AI-visibility tracking service and its MCP endpoint, the one tool dependency.
- Removed a product link in the worked example; InvoiceKit and DeployFast are marked as illustrative names.
- Replaced the inline `python3` heredoc with `scripts/slop_check.py` (same pattern, runs as a plain script). Since 0.1.1 the pattern is split into named rules so `--allow` can skip the ones a house style permits.
- Grounding points at the site's own pages and fact files instead of a brand fact file; target-file lists include Astro paths; the site's own house style wins where it conflicts.

**Toolkit packaging (this plugin)**

- Script paths in each `SKILL.md` point at `${CLAUDE_PLUGIN_ROOT}/skills/<skill>/scripts/`.
- Commands follow the toolkit's no-prompt rules: `internal-link-graph.mjs` gained `--out=<file>` so no shell redirect is needed, and the anchor-usage search uses the Grep tool or a plain `grep -rnF` instead of an `rg` regex with backslash escapes.
