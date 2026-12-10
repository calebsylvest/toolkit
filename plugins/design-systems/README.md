# design-systems

Score a design system on ten levels and see what the next level needs.

```
/design-systems:level                      # the current repo
/design-systems:level ../my-ui-library     # another repo
/design-systems:level https://www.figma.com/design/<fileKey>/<name>?node-id=<id>
/design-systems:level . <figma-url> --target 6 --out docs/design-system-level.md
```

It writes a Markdown report: the score with partials (`3 (partial 5, 9)`), confidence, one line of evidence for each check, the gap to the next level and to the target, the top three next steps, and what would change the score. Read only: the report is the only file it writes.

## The levels

From the article [What level is your design system?](https://calebsylvest.com/writing/what-level-is-your-design-system/):

| # | Level | In one line |
|---|---|---|
| 1 | Reference | A written guide says what the brand looks like |
| 2 | Designed | Real screens or built pages exist in that style |
| 3 | Defined | Color, type, spacing and radius are named once, and designs use the names |
| 4 | Componentized | Components with variants and states are built from the names |
| 5 | Coded | The same tokens and components exist in code, and the product uses them |
| 6 | Synced | One side is the named source of truth, and tooling carries changes to the other |
| 7 | Documented | A reference says when to use each piece and when not to |
| 8 | Governed | An owner, versions, a change process and automatic checks |
| 9 | Agent-ready | Agents build from the system by default, and corrections become rules |
| 10 | Measured | Adoption, deviations and impact are measured, and the system changes because of them |

A system is at the highest level where every check of that level and all below is met; unknown counts as not met. The number isn't a grade: a one-person site can be done at 4 or 5.

## What's inside

```
design-systems/
├── .claude-plugin/plugin.json
├── PLAN.md                         ← form, rubric and output decisions
├── skills/level/
│   ├── SKILL.md                    ← /design-systems:level
│   ├── references/rubric.md        ← the checks, signals and evidence rules (edit this to update the scale)
│   ├── references/figma.md         ← the Figma MCP path
│   └── scripts/scan_ds.py          ← evidence scanner (stdlib Python, read only)
├── templates/report.md             ← the report the skill fills in
└── examples/                       ← sample reports on public repos
```

## The scanner

`scan_ds.py` walks a repo once and prints candidates per level: token files and CSS custom properties (semantic vs raw-scale names), raw color literals (separating `var()` fallbacks and masks), Tailwind arbitrary values, component candidates with variant and state hints, Code Connect files, Storybook and per-component docs, changelogs, CODEOWNERS, lint configs, CI workflows, agent rule files and MCP config. It never scores; the skill reads the files it lists and decides each check.

```bash
python3 plugins/design-systems/skills/level/scripts/scan_ds.py <repo-root> [--json]
```

## Figma

With the Figma MCP server connected, the skill samples a Figma file read only (`get_metadata`, `get_variable_defs`, `search_design_system`, `get_libraries`, `get_code_connect_map`) and scores it with the same rubric. See [references/figma.md](skills/level/references/figma.md). This path is written but not yet tested against a real file.

## Examples

| Repo | Score | Target | Why |
|---|---|---|---|
| [primer/react](examples/primer-react.md) | 5 est. (partial 6, 7, 8, 9, 10) | 10 | Strong everywhere, but no drift check and no written source of truth hold it at 5 |
| [shadcn-ui/taxonomy](examples/taxonomy.md) | 0 (partial 2, 3, 4, 5) | 5 | Tokens and components are solid; nothing written says what the brand is, and off-scale values keep 3 partial |
| [calebsylvest/toolkit](examples/toolkit.md) | 0 | none | No interface, so no design system needed: the control case |
