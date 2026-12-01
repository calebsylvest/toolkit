---
name: internal-linking
description: Runs reverse internal linking in the user's site repo, editing high-traffic informational posts in place to add contextual links and callouts to the pages that matter (work, case studies, services, contact, or pricing, use-cases, vs and tools pages on a product site), and ships a before/after inbound-link table. Use when the user asks about internal linking, orphan pages, a blog that gets traffic but no enquiries or signups, link equity, topic clusters, or why key pages don't rank.
metadata:
  version: 1.0.0-toolkit.1
  adapted_from: Illyism/seo-skills@88b0052 (plugin 1.3.0), seo/internal-linking, by Ilias Ism (Illyism). MIT as declared in the repo's plugin.json and README (the repo has no LICENSE file).
  adapted: 2026-12-01 for small portfolio and content sites (toolkit seo plugin)
---

# Internal linking

Route the traffic and link equity that informational posts already earn into the pages that matter. The output is edited content and route files plus a before/after inbound-link table. A list of "suggested links" with no edits is a failed run.

## Why blogs earn traffic and no enquiries

On many sites, informational posts (`how to format JSON`, `what is a design token`) pull most of the organic visits and most of the external backlinks. The pages that convert, such as `/work`, `/case-studies/*`, `/services` and `/contact` on a portfolio, or `/pricing`, `/use-cases/*`, `/vs/*` and `/tools/*` on a product site, sit several clicks from the homepage with one footer link each.

Google passes ranking signals through internal links, and visitors follow links that appear while they are still reading. When the blog never links to the key pages in body copy, those pages get neither the equity nor the clicks. Fixing that needs no new content and no new backlinks.

## Inputs

```
REPO:        framework and content paths (src/content/, src/pages/, app/, pages/, content/)
TRAFFIC:     Search Console export (pages, clicks, last 90 days) OR none
MONEY PAGES: the target prefixes, confirmed with the user. Portfolio: work, case-studies, services, contact.
             Product site: pricing, use-cases, vs, alternatives, tools, features, integrations, compare.
SITE URL:    production origin, to normalize absolute links
```

## Step 1: Build the internal link graph

Copy `${CLAUDE_PLUGIN_ROOT}/skills/internal-linking/scripts/internal-link-graph.mjs` into the repo's `scripts/` and run it from the repo root. It only reads source files, and prints JSON or writes it to the `--out=` file. It understands Next.js (`app/`, `pages/`), Astro (`src/pages/`, `src/content/`, with `src/layouts/` counted as sitewide) and plain `content/` folders. Adjust `routeOf()` if the repo maps files to URLs differently.

```bash
node scripts/internal-link-graph.mjs --site=https://example.com --money=work,case-studies,services,contact --out=seo/internal-link-graph.before.json
```

If key pages are generated from a data file (for example `/case-studies/[slug]` built from a collection or `data/projects.ts`), add those routes to the graph by hand; the script only sees file-backed pages.

### Classify every page

```
Page
├── money = true
│   ├── contextualInbound < 3     → ORPHAN TARGET (fix first)
│   ├── contextualInbound 3-9     → UNDERLINKED TARGET
│   └── contextualInbound >= 10   → OK, skip
└── money = false (blog, notes, docs, guides)
    ├── Top 20 by Search Console clicks (90 days) → SOURCE
    ├── No traffic data available → top 20 by contextualInbound from the graph → SOURCE
    └── Everything else → leave alone this run
```

Footer and nav links do not count toward the `< 3` threshold. A sitewide footer link is one template link repeated, and it carries none of the topical context a body link carries.

Snapshot the "before" counts for every target into `seo/internal-links-report.md` before editing anything, and keep the before graph as `seo/internal-link-graph.before.json`.

## Step 2: Contextual anchor injection

Match each SOURCE post to 1-3 targets whose topic the post already discusses. A post on design tokens matches a design-system case study; it does not match an unrelated branding project.

### Placement and anchor rules

1. **At least 1 new target link in the upper 40% of the body** (measured by character offset after frontmatter). Readers drop off as they scroll, and links near the top get more clicks and are found sooner by crawlers than a "Related reading" block at the bottom. Check every edited post with the bundled script (copy `${CLAUDE_PLUGIN_ROOT}/skills/internal-linking/scripts/money-link-position.mjs` into `scripts/` too):

   ```bash
   node scripts/money-link-position.mjs --money=work,case-studies,services,contact src/content/blog/*.md*
   ```

   It prints the position, PASS or FAIL per file, and exits non-zero if any post fails. Code blocks count toward length, so a post with a long code sample needs its link above the sample.
2. **2-4 new target links per post, at most 1 inline link per target per post.** A second inline link to the same URL from the same page adds nothing. A post that matches only 1 target gets 1 inline link; never add an unrelated target to reach 2. The Step 3 callout may point at a target the post already links inline, because it is a conversion block placed for the click, not a second equity link.
3. **Anchors are 3-7 descriptive words** that say what the target page is: `how we rebuilt the token pipeline`, `design-system work for product teams`, `book a design-engineering review`. Never `click here`, `this project`, `learn more`.
4. **Vary anchors across the site.** Each target gets at least 5 distinct anchors (or 1 per linking page when fewer than 5 pages link to it; callout text counts), and no exact anchor is reused more than 3 times sitewide. Twenty identical two-word anchors look manufactured and give Google one narrow signal instead of the full topic.
5. **Links stay dofollow.** Never add `rel="nofollow"` to an internal link; it discards the equity you are routing.
6. **Edit minimally.** Wrap an existing phrase when it fits. If none fits, add 1 new sentence that is useful on its own. Never rewrite the paragraph.

Check current anchor usage per target before choosing new ones. Use the Grep tool, or one plain command per target, and read the anchor text off each matching line:

```bash
grep -rnF "](/work/tokens" src/content
```

### Example diff

```diff
 Design tokens name a decision once so every platform can read it.
-Most teams export them once and never look at them again.
+Most teams export them once and never look at them again, which is the
+problem [the token pipeline rebuild for Acme](/work/acme-tokens) set out
+to fix.
```

## Step 3: Contextual callouts

Add 1 inline callout per SOURCE post (2 for posts over 2,500 words) that hands the reader straight to the matching page.

```
What does the post's topic map to?
├── A case study or project (/work/*, /case-studies/*)
│   └── Callout naming the problem and the outcome, linking to that page
├── A service (/services/*)
│   └── Callout naming who it is for and what they get
├── An interactive tool (/tools/*) that accepts input
│   └── Callout with a prefilled query param: ?url=, ?topic=
└── Nothing specific
    └── Link /contact (or /pricing on a product site) with a reason that fits the post's reader. Never a generic "Get in touch".
```

Place the callout directly after the section that explains the problem and before the step-by-step fix. That is the moment the reader wants the shortcut.

Take every number in a callout (price, result, timeframe) from a page or file on the site that already states it. Never invent one; if it isn't stated anywhere, leave the number out.

Use the repo's existing callout or card component if it has one. If it has none, create a small one that renders a real `<a href>`. In Astro:

```astro
---
// src/components/Callout.astro
const { title, description, href, cta } = Astro.props
---
<aside class="callout">
  <p class="callout-title">{title}</p>
  <p>{description}</p>
  <a href={href}>{cta}</a>
</aside>
```

Usage in an MDX post:

```mdx
<Callout
  title="See the token pipeline in practice"
  description="How one design system went from hand-copied hex values to a single token source."
  href="/work/acme-tokens"
  cta="Read the case study"
/>
```

A real `<a href>` counts as a crawlable internal link. Never build callouts with `onClick` navigation; crawlers ignore it.

## Step 4: Hub, lateral and breadcrumb check

```
For every target page and every SOURCE post:
├── /work/* or /case-studies/* → links to the work index + 2 related projects + /contact
├── /services/*                → links to /contact + the 1-2 case studies that show the service
├── /tools/*                   → links to the tools index + 2-3 related tools + 1 post explaining the concept
├── /blog/* or /notes/*        → links to its category or hub page + 1-2 posts in the same cluster
└── All                        → BreadcrumbList JSON-LD + visible breadcrumb matching the URL path
```

Every target page must sit at click depth <= 3 from the homepage. Pages deeper than 3 clicks get crawled less often and inherit less homepage equity.

Create a missing index page (`/work`, `/tools`) once the section has 2 or more child pages; a hub with no page breaks both breadcrumbs and lateral linking. With 1 child, skip the hub, end the breadcrumb at Home, and note "create `/<section>` with the 2nd page" in the report. A one-item hub is a thin page, and the graph counts the hub itself as a target that then needs 3 inbound links of its own.

## Step 5: Verify and report

1. Re-run `scripts/internal-link-graph.mjs` with the same flags and `--out=seo/internal-link-graph.json`. Done means `orphanMoneyPages` is `[]`, or every remaining orphan is listed in the report with the reason.
2. Run the repo's build and link checker if one exists. Fix any broken link before handing off.
3. Write the after counts next to the before counts in `seo/internal-links-report.md`:

```markdown
# Internal links report
Run: YYYY-MM-DD | Sources edited: 8 | Links added: 19 | Callouts added: 8

| Target | Before (contextual) | After | Anchors used | Source posts |
| --- | --- | --- | --- | --- |
| /work/acme-tokens | 1 | 6 | 5 distinct | design-tokens-101, figma-to-code, ... |
| /services/design-systems | 0 | 4 | 4 distinct | ... |

Remaining orphans: /work/old-brand (no matching source topic; needs a post)
```

## Output

Every run ends with:

1. `scripts/internal-link-graph.mjs`, `scripts/money-link-position.mjs`, and `seo/internal-link-graph.before.json` and `seo/internal-link-graph.json`.
2. In-place edits to SOURCE posts: contextual links and 1 callout each.
3. New or fixed hub/index pages and breadcrumbs.
4. `seo/internal-links-report.md` with the before/after table and remaining orphans.

## Do not

- Count nav or footer links as contextual inbound links
- Dump links into a bottom-of-post "Related reading" block as the only fix
- Reuse one exact anchor more than 3 times sitewide
- Add `nofollow` to internal links
- Link a post to a target whose topic the post does not discuss
- Hand back suggestions without editing files
