# Design-system level: toolkit

**Score: 0** · **Target: none** · **Confidence: high**
Scored 2026-12-10 by the `design-systems:level` skill against the [levels rubric](https://calebsylvest.com/writing/what-level-is-your-design-system/). Source: [calebsylvest/toolkit](https://github.com/calebsylvest/toolkit) at `73a2dae`. Read: README, CONTRIBUTING, the marketplace manifest, every plugin's README and skills.

## Summary

This repo is a Claude Code plugin marketplace: Markdown skills, agent definitions, templates and two small scripts. It has no interface, so it has no design system and needs none. The scanner found no tokens, components, pages, stories or styles. The score is 0 and the target is none: a low number here is the right number, not a gap.

## Checks

| Level | Check | Result | Evidence |
|---|---|---|---|
| 1 Reference | Written guide: logo, colors, typefaces | not met | No brand guide; nothing to brand |
| 2 Designed | Main screens or built pages follow the guide | not met | No page or screen files |
| 3 Defined | a. Values named | not met | No CSS, tokens or theme config |
| | b. Names say purpose | not met | — |
| | c. No stray raw values | not met | No styles at all (vacuous; scored not met because 3a fails) |
| 4 Componentized | a–c | not met | No UI components |
| 5 Coded | a–c | not met | — |
| 6 Synced | a–c | not met | — |
| 7 Documented | a–b | not met | Docs exist (README, CONTRIBUTING, per-plugin READMEs) but document plugins, not a design system |
| 8 Governed | a. Owner | not met | A maintainer reviews and merges (README, "How things get in"), but there is no design system to own |
| | b–d | not met | — |
| 9 Agent-ready | a–d | not met | The repo is full of agent rules, none about design |
| 10 Measured | a–d | not met | — |

## Gap to the next level

None: the target is none. If the toolkit ever ships a page (a catalog site for the marketplace, say), the rubric's starting point for a one-person coded site is 5, and the first step would be a short `DESIGN.md` for that page.

## Top three next steps

1. **Nothing to do for the design system.** Re-score only if the repo gains an interface.
2. **If a catalog page is added,** write its `DESIGN.md` first (level 1), then name its colors and type as CSS custom properties (level 3).
3. **Keep this report as the control case.** It shows the skill reports "none needed" instead of inventing a gap.

## What would change this score

Adding any interface to the repo. Nothing else.
