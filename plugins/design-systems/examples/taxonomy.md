# Design-system level: Taxonomy

**Score: 0 (partial 2, 3, 4, 5)** · **Target: 5** · **Confidence: high**
Scored 2026-12-10 by the `design-systems:level` skill against the [levels rubric](https://calebsylvest.com/writing/what-level-is-your-design-system/). Source: [shadcn-ui/taxonomy](https://github.com/shadcn-ui/taxonomy) at `298a885` (an archived example app built with Next.js, Tailwind and shadcn/ui components). Read: README, `styles/globals.css`, `tailwind.config.js`, `components/ui/button.tsx`, `content/docs/documentation/style-guide.mdx`, the marketing, auth and dashboard pages, and every Tailwind arbitrary value the scanner found.

## Summary

A small, tidy app on a component kit: semantic color tokens with a dark theme, 66 components with `cva` variants, and pages that import them. It scores 0 because nothing written says what the brand is: the "style guide" page is a typography test copied from Tailwind's docs. Above that, 57 arbitrary values (`text-[12px]`, `w-[350px]`, `h-[180px]`) keep level 3 partial. Levels 4 and 5 hold on their own; the work is at the bottom of the ladder.

## Checks

| Level | Check | Result | Evidence |
|---|---|---|---|
| 1 Reference | Written guide: logo, colors, typefaces | not met | `content/docs/documentation/style-guide.mdx` tests Tailwind Typography; no logo, color values or typefaces are written anywhere outside code |
| 2 Designed | Main screens or built pages follow the guide | partial | 38 page files (marketing, auth, dashboard, editor, docs) are built; with no guide, "follow the guide" can't be checked |
| 3 Defined | a. Values named | met | `styles/globals.css` names colors and radius as CSS custom properties (light and `.dark`); type and spacing use Tailwind's named scale (`text-sm`, `p-4`) |
| | b. Names say purpose | met | `--muted-foreground`, `--destructive`, `--border`, `--ring`, `--card-foreground` |
| | c. No stray raw values | partial | 57 arbitrary values: off-scale type (`text-[12px]` in the blog page, `text-[10px]` in `components/search.tsx`, `text-[0.8rem]` in the calendar), fixed widths (`w-[350px]` on login and register, `w-[800px]` in the editor), repeated heights (`h-[180px]` ×6 on the marketing page). The 1px ones in `ui/separator.tsx` and `ui/scroll-area.tsx` are hairlines and would be allowed if listed |
| 4 Componentized | a. Core component library on the names | met | `components/ui/` has button, input, card, navigation-menu and 40+ more, styled with the token classes (`bg-primary`, `text-muted-foreground`) |
| | b. Variants and states | met | `ui/button.tsx`: `cva` with `variant` and `size`, `focus-visible` and `disabled` states; 18 component files carry variants |
| | c. Screens assembled from components | met | 23 of 38 page files import from `components/`; the rest are layouts and loading states |
| 5 Coded | a. Tokens in code | met | `globals.css` and `tailwind.config.js` |
| | b. Coded components match designed ones | met | Code-first: there is no design file, so code is the only copy |
| | c. Product uses them | met | The pages import the components (4c) |
| 6 Synced | a. Source of truth named in writing | not met | Nothing names code as the source |
| | b. Changes flow by tooling | not met | No design side to sync to, and no token build |
| | c. Drift check | not met | None |
| 7 Documented | a. Use, don't, states, examples per component | not met | `content/docs/documentation/components.mdx` demos a few MDX components; no per-component guidance |
| | b. Documents only what exists | met | What is documented exists |
| 8 Governed | a. Owner | not met | No CODEOWNERS or maintainer line |
| | b. Versions and notes | not met | `version` 0.2.0 in `package.json`, no changelog |
| | c. Change and deviation process | not met | None |
| | d. Automatic checks on product work | not met | `.eslintrc.json` with `eslint-plugin-tailwindcss`, but no CI workflow runs it, and no rule forbids arbitrary values |
| 9 Agent-ready | a. Machine-readable rules with reasons | not met | No agent rule files |
| | b. Agents can reach components | met | The components are in the repo |
| | c. Audit on agent output | not met | None |
| | d. Corrections become rules | not met | None |
| 10 Measured | a–d | not met | None |

## Gap to the next level

**To reach 1:** a written guide with the logo, the color values (light and dark) and the typefaces, that people would cite.

**To reach the target (5):** then 2b, the pages checked against that guide; 3c, the 57 arbitrary values either replaced with scale values or listed with a reason (layout widths and the 1px hairlines are candidates to list; `text-[10px]` and `text-[12px]` are not). Levels 4 and 5 already hold.

**Done when:** a `DESIGN.md` records the brand and the token values, and a search for Tailwind arbitrary values returns only listed exceptions.

## Top three next steps

1. **Write a `DESIGN.md`.** Logo, the semantic colors from `globals.css` with their values, typefaces, the type and spacing scale, and the allowed exceptions (layout widths, 1px hairlines) with reasons. This closes level 1 and makes 2b checkable; the score becomes 2. With step 2 it reaches 5, because 3a–b, 4 and 5 already hold. The same file later carries level-7 and level-9 rules.
2. **Clear the off-scale values.** Replace `text-[10px]`, `text-[12px]` and `text-[0.8rem]` with the type scale, name the repeated `h-[180px]` and `w-[350px]`, and list what stays. Closes 3c.
3. **Turn on the Tailwind lint in CI.** `eslint-plugin-tailwindcss` is already installed; enable its `no-arbitrary-value` rule (with the listed exceptions) and run the lint on pull requests. It keeps 3c closed and is the first piece of 8d.

## What would change this score

- A brand guide outside the repo (a Figma file or a page on the live site) would meet 1 if the README linked to it; the score would then be 2 until 3c closes.
- The target assumes one product built by a small team. If agents start generating pages, the rubric's starting point is 6, with level-9 rules written early.
