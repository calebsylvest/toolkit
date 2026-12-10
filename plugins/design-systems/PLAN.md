# Plan: design-system levels

A skill that scores where a design system sits on the ten levels in [What level is your design system?](https://calebsylvest.com/writing/what-level-is-your-design-system/) and says what the next level needs. It should work inside a codebase or on a Figma file, and its report should serve three uses: a quick maturity score, the first step of a deeper design-system audit, and the checklist an agent-ready starter kit is built against.

Decisions marked **(guess)** were made without the maintainer's input and are open to change.

## Form

| Surface | Options | Pick |
|---|---|---|
| Codebase | A Claude Code skill plus a read-only scanner script | **Skill** (`/design-systems:level`) with `scan_ds.py`: the scanner gathers candidates fast and repeatably, the skill reads them and judges, which a script alone can't |
| Figma | (1) a Figma plugin; (2) the Figma MCP used ad hoc; (3) the same skill reading the file through the Figma MCP | **(3)**: one rubric and one report for both sides, no second codebase or store listing, and levels 5–9 come from the repo in the same run. A plugin is the next step only if sampling proves too coarse for large files (counting every unbound value) **(guess)** |

New plugin `design-systems` rather than a skill in an existing one: none of the current plugins share its purpose, and the "Design system review" candidate in [CANDIDATES.md](../../CANDIDATES.md) can join it later.

## Rubric

In `skills/level/references/rubric.md`, separate from the skill so it can change without touching the steps. Per level: the checks (from the article's one-page rubric), the **code** signals, the **Figma** signals, the evidence the report must quote, and what partial looks like. Scoring follows the article: cumulative, evidence decides, unknown is not met, partials never count, `est.` for anything not read.

Calls the article leaves open, made here:

- **Out-of-repo evidence** (a docs site, a Figma library) counts if opened; linked but not opened makes the check and the score `est.` **(guess)**
- **Library repos** score product checks (2, 4c, 5c) from consumers they can see, otherwise unknown **(guess)**
- **Allowed raw values:** listed breakpoints, image `sizes`, 1px hairlines, `var()` fallbacks equal to the token, and mask gradients **(guess for the last two)**
- **Tailwind:** the default theme scale counts as named type and spacing (3a); arbitrary values (`p-[13px]`) count as raw (3c) **(guess)**
- **No interface:** the target is "none" and the report says so instead of inventing a gap **(guess)**

## Output

A Markdown report (`templates/report.md`): score with partials and `est.`, target, confidence (high, medium, low), a table of all 28 checks with met / partial / not met / unknown and one line of evidence each, the gap to the next level and to the target, the top three next steps (lowest unmet check first), and what would change the score.

## Tested on

| Repo | Score | Note |
|---|---|---|
| primer/react | 5 est. (partial 6, 7, 8, 9, 10) | Mature library held at 5 by no drift check and no written source of truth |
| shadcn-ui/taxonomy | 0 (partial 2, 3, 4, 5) | Good tokens and components, no written brand reference |
| calebsylvest/toolkit | 0, target none | No interface: the control case |

Not yet tested: the Figma path against a real file (needs a Figma URL to try), and a repo with DTCG token files and a Style Dictionary build.

## Next

1. Run the Figma path on a real library file and fix `references/figma.md` from what the tools return.
2. A short "quiz" mode for pitches: the ten levels as yes/no questions with an `est.` score, when there's no repo or file to read **(guess)**.
3. Merge the "Design system review" candidate into this plugin as a second skill: audit agent-built screens against the system and turn corrections into rules (level 9c–d).
