---
name: level
description: Score a design system on the ten design-system levels (Reference, Designed, Defined, Componentized, Coded, Synced, Documented, Governed, Agent-ready, Measured) from evidence in a codebase or a Figma file, and say what the next level needs. Use when asked what level a design system is at, how mature or AI-ready it is, for a design-system audit or maturity score, or what to do next to move it up a level. Writes a Markdown report with the score, confidence, evidence per check, the gap and the top three next steps.
---

# Design-system level

Score a design system on the levels in `${CLAUDE_PLUGIN_ROOT}/skills/level/references/rubric.md` and write a report with `${CLAUDE_PLUGIN_ROOT}/templates/report.md`. Read the rubric in full before scoring: it holds the checks, the signals and the evidence rules, and it is updated separately from this file.

The score is the highest level where every check of that level and every level below is met. Evidence decides each check, unknown counts as not met, and partials above the score are listed but never raise it. The number isn't a grade: the target is set separately, and many systems are done at 3, 4 or 5.

## Inputs

```
/design-systems:level [path-or-figma-url ...] [--target N] [--out <file>]
```

- No argument: score the current repo.
- A folder: score that repo. A Figma design URL: score that file (see the Figma section). Both: score them together as one system.
- `--target N`: use this target instead of proposing one.
- `--out <file>`: where to write the report. Default: `design-system-level.md` at the repo root; ask before overwriting an existing file.

Read only. This skill never edits the system it scores; the report is the only file it writes.

## Steps

### 1. Gather evidence (codebase)

Run the scanner on the repo root. It walks the tree once, skips dependencies and build output, and prints a Markdown inventory per level:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/level/scripts/scan_ds.py <repo-root>
```

The output lists candidates only: token files and CSS custom properties, raw color literals and Tailwind arbitrary values, component candidates and their variant and state hints, Code Connect files, Storybook and per-component docs, changelogs, CODEOWNERS, process docs, lint configs, CI workflows with the check keywords they contain, agent rule files (and whether they mention design and give reasons), MCP config, and measurement scripts. Add `--json` for the raw data.

Then **read** what it found, at least:

- the README (and any docs site, brand page or Figma file it links to),
- the token source and one semantic layer,
- the five files with the most raw values, to decide whether they are stray or allowed (the rubric lists what's allowed),
- one core component end to end: its code, story, docs entry and Code Connect file,
- two pages or example apps, to see whether they import the components,
- `CONTRIBUTING.md`, `CODEOWNERS`, the changelog head, the lint configs and the CI workflow that runs on pull requests,
- every agent rule file the scanner flags as mentioning design, and the MCP config.

Note what you read. A check you mark from the scanner alone, without opening the file, is `est.`

### 2. Gather evidence (Figma)

When the user gives a Figma design URL, or the repo has Code Connect and the Figma MCP server is connected, follow `${CLAUDE_PLUGIN_ROOT}/skills/level/references/figma.md`: start a session, then sample the cover, one screens page, the library and three or four components with `get_metadata`, `get_variable_defs`, `search_design_system`, `get_libraries` and `get_code_connect_map`. Read only. If the Figma MCP isn't connected, score from the repo and list the Figma checks as unknown, with what a Figma URL would confirm.

### 3. Score

Walk up from level 1. For each check in the template, write **met**, **partial**, **not met** or **unknown**, with one line of evidence: a path, URL or Figma node, plus the fact that decides it ("12 of 66 pages import `components/ui`", "stylelint extends a config that forbids raw colors: rules not in this repo, est."). Then:

- **Score** = the highest N with every check of 1..N met. If level 1 fails, the score is 0: say so plainly, and that many coded systems start there because nobody wrote the guide down.
- **Partials** = levels above N with at least one check met or partial.
- **est.** goes on the score when any check counted toward it rests on evidence you didn't open.
- **Confidence:** high when every check was read from files; medium when some are est. or sampled; low when most are unknown.
- **Target:** use `--target` if given; otherwise propose one from the rubric's factor table with a one-line reason. Write "none" for a project with no interface, and skip the gap.

Don't round up. A level whose checks are all met above an unmet one still counts only as partial; say so in the summary when it happens, because it shows the work is uneven, not missing.

### 4. Gap and next steps

- **Gap:** each unmet check of level N+1, then of each level up to the target, lowest first, with the evidence that will show it met.
- **Top three next steps:** the three actions that move the score most for the least work. Start with the lowest unmet check: work above the gap doesn't count until it closes. Name the file, setting or script each touches. Prefer steps that also help higher levels (a `DESIGN.md` written for level 1 later carries the level 7 and 9 rules).
- **What would change this score:** each unknown or est. check and who or what would confirm it.

### 5. Write the report

Fill `${CLAUDE_PLUGIN_ROOT}/templates/report.md` and save it where `--out` says. Keep every row of the checks table, even unknown ones. In chat, reply with the score line, the summary and the path to the report; don't paste the whole report.

## Guardrails

- Don't run the project's build, tests or scripts to gather evidence. Reading files and running the scanner is enough.
- Don't install anything. If the scanner can't run (no `python3`), gather the same evidence with your file-search tools and say so in the report.
- Quote file paths relative to the repo root. Leave out secrets, tokens and personal names that appear in configs.
- When the user's own words disagree with the files ("we have a design system"), the files win; put the disagreement under "What would change this score".

## Examples

`${CLAUDE_PLUGIN_ROOT}/examples/` holds sample reports on public repos: a design-system library with an MCP server and Code Connect, a small app built on a component kit, and a repo with no interface.
