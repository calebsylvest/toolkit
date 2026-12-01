---
name: seo-title-optimization
description: Rewrite and audit page titles, title tags, frontmatter titles, H1 alignment and bulk title improvements. Use when the user mentions titles, title tags, SERP titles, metadata titles, SEO titles, CTR, truncation, or asks to improve titles across pages.
metadata:
  version: 1.0.0-toolkit.1
  adapted_from: Illyism/seo-skills@88b0052 (plugin 1.3.0), seo/seo-title-optimization, by Ilias Ism (Illyism). MIT as declared in the repo's plugin.json and README (the repo has no LICENSE file).
  adapted: 2026-12-01 for small portfolio and content sites (toolkit seo plugin)
---

# SEO title optimization

Improve page titles for rankings and click-through rate.

## Core rule

Treat the search results page as the brief. Identify the target query, look at what already ranks when you can, then write the clearest title that matches the page and the search intent.

## Title formula

Start with:

```text
Primary keyword + modifier / benefit + brand
```

Examples:

- `Client Portal Software for Accountants`
- `Best AI Presentation Makers in 2026`
- `SEO Title Generator: Write Better Titles in 2026`
- `Emergency Plumber Dublin - 24/7 Same-Day Service`

## Checklist

For each title:

- Put the primary query near the front.
- Align `title`, meta description, H1 and URL slug around the same topic.
- Match the page type: pricing, support, docs, login, product, comparison, review, guide, pillar, definition, how-to, listicle, case study or portfolio piece.
- Keep the important words visible before truncation.
- Aim for 40-55 characters when possible.
- Prefer human clarity over keyword stuffing.
- Make every title unique.
- Mirror results-page patterns when useful: `best`, `top`, numbers, year, comparison terms.
- Avoid useless titles like `Home`, `About`, `Work`, `Products` or vague category labels.
- Avoid changing slugs just to match temporary numbers or years.

## Blog post title patterns

Match the title to search intent:

- **Beginner guide:** for beginners or new concepts. Pattern: `Beginner's Guide to [Topic]` or `[Topic]: What It Is & How to Use It`.
- **Pillar post:** for broad evergreen topics. Pattern: `The Complete Guide to [Topic]`, `How to [X] (Basics, Tips & Resources)` or `Everything You Need to Know About [Topic]`.
- **Definition post:** for "what is" intent. Pattern: `What Is [Term]?` or `What Is [Term] & How to [Use It]`.
- **How-to post:** for task intent. Pattern: `How to [Task]`, `How to [Task] Without [Obstacle]` or `How to [Task] Like an Expert`.
- **Listicle:** for rankings, curated tools or summarized tips. Pattern: `10 [Things] to [Benefit]` or `[Number] Best [Tools/Ideas] for [Audience] in [Year]`.
- **Checklist:** for task lists. Pattern: `[Topic] Checklist: [Number] Tips to [Outcome]`.
- **Comparison:** for vs intent. Pattern: `[A] vs [B]: [Decision/Outcome]`.
- **Error/problem:** for troubleshooting intent. Pattern: `What Does [Error] Mean?` or `How to Fix [Problem]`.
- **Case study:** for portfolio and client work. Pattern: `[Client or Project]: [Outcome] with [Method]` or `How [Client] [Achieved Outcome]`.

Pick one pattern per page. Don't mix title formats unless the results page clearly does.

Useful modifiers: `Best`, `Top`, `Complete`, `Beginner's Guide`, `Examples`, `Template`, `Free`, `2026`, `Essential`.

Avoid hype-heavy modifiers unless the results page supports them: `Shocking`, `Unbelievable`, `Jaw-dropping`, `Guaranteed`.

## Workflow

1. Identify the primary keyword, or infer it from the page, slug, H1 and content.
2. Determine search intent: informational, commercial, transactional, local, comparison, pricing, support, docs, login, beginner guide, pillar, definition, how-to, listicle or case study.
3. If you have results-page data (a plain web search, or a Search Console export the user supplies), compare top-ranking titles for repeated structures, modifiers, length and wording. If you have none, say so and work from the page alone.
4. Choose the title pattern that best matches the intent.
5. Draft 3-5 title options.
6. Pick the title that is accurate, concise and most likely to earn the click.
7. If editing files, update the frontmatter `title` (in Astro, also check what the layout puts in `<title>` and any `titleTemplate` or site-name suffix). Adjust H1, meta description or slug only when the user asked or the mismatch is clearly harmful.
8. For bulk work, return a before/after table and explain the pattern used.

## Common fixes

**Too vague**

```text
Home
```

Becomes:

```text
AI Customer Support Chatbot for SaaS Teams
```

**Too bloated**

```text
The Ultimate Complete Guide to the Many Benefits of Digital Signage for Businesses
```

Becomes:

```text
8 Digital Signage Benefits for Businesses
```

**Wrong page intent**

```text
Plans for Growing Teams
```

Becomes:

```text
Client Portal Pricing
```

## Bulk rewrite output

When auditing several pages, use this format:

```markdown
| Page       | Current title | Suggested title                          | Why                                 |
| ---------- | ------------- | ---------------------------------------- | ----------------------------------- |
| `/example` | `Home`        | `Client Portal Software for Accountants` | Adds main query and product clarity |
```

Keep explanations short. The output should help the user approve or edit quickly.
