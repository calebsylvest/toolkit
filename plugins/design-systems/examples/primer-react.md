# Design-system level: Primer React

**Score: 5 est. (partial 6, 7, 8, 9, 10)** · **Target: 10** · **Confidence: medium**
Scored 2026-12-10 by the `design-systems:level` skill against the [levels rubric](https://calebsylvest.com/writing/what-level-is-your-design-system/). Source: [primer/react](https://github.com/primer/react) at `83436c2` (shallow clone). Not opened: primer.style, the Primer Figma library, `@primer/primitives` and `@primer/stylelint-config` (packages outside this repo). Sampled: README, `stylelint.config.mjs`, `package.json` scripts, `.github/workflows/ci.yml`, `figma_connect_publish.yml`, `codescan.yml`, `component-api-health.md`, `.github/instructions/css.instructions.md`, `.mcp.json`, `packages/mcp/src/server.ts` (tool list), `contributor-docs/`, `CODEOWNERS`, the Button folder, and the files with raw color values.

## Summary

Primer React is a mature, heavily automated component library: tokens from a separate primitives package, 100+ components with variants, states, stories and per-component docs metadata, Code Connect published from CI, changesets, lint and visual regression on every pull request, and its own MCP server for agents. The score stops at 5 because nothing in the repo checks that Figma and code still agree (6c), and no sentence names the source of truth (6a). Levels 7–9 are nearly complete above that gap. Levels 1 and 2 rest on primer.style and the Figma library, which this run didn't open, so the score is an estimate.

## Checks

| Level | Check | Result | Evidence |
|---|---|---|---|
| 1 Reference | Written guide: logo, colors, typefaces | met (est.) | README links to `primer.style/react`; Primer's foundations live on primer.style. Not opened in this run |
| 2 Designed | Main screens or built pages follow the guide | met (est.) | A library, not a product: consumers are outside the repo. `examples/nextjs` and `examples/theming` build pages from the components; GitHub's own UI is the main consumer (not inspected) |
| 3 Defined | a. Values named | met | Color, type, spacing and radius come from `@primer/primitives` as CSS custom properties; `contributor-docs/authoring-css.md` says to use them for "size, typography, and color values" |
| | b. Names say purpose | met | `--bgColor-danger-muted`, `--fgColor-*`, `--control-checked-bgColor-rest`; component-level aliases such as `--banner-bgColor` |
| | c. No stray raw values | met | 12 bare literals in 7 files, all 1px hairline `box-shadow`s or story helpers; 19 more are `var()` fallbacks equal to the token (`ToggleSwitch.module.css`) and 10 are mask gradients. Allowed by the rubric |
| 4 Componentized | a. Core component library on the names | met | 102 component candidates in `packages/react/src/<Component>/`, including Button, TextInput, Card, NavList, UnderlineNav |
| | b. Variants and states | met | `Button` stories cover primary, danger, invisible, small/medium/large, disabled, inactive, loading; 49 component files carry variant props |
| | c. Screens assembled from components | met (est.) | The example apps import from `@primer/react`; product screens are outside the repo |
| 5 Coded | a. Tokens in code | met | `@primer/primitives` dependency; 8,900+ `var(--…)` uses |
| | b. Coded components match designed ones | met (est.) | 52 Code Connect files (`*.figma.tsx`) map components to the Figma library, e.g. `Button/Button.figma.tsx`. Figma side not opened |
| | c. Product uses them | met (est.) | Published as `@primer/react`; consumers not inspected |
| 6 Synced | a. Source of truth named in writing | not met | No sentence in README, `contributor-docs/` or the ADRs names code or Figma as the source. Code Connect publishing from code implies code, but the rubric asks for it written |
| | b. Changes flow by tooling | met | `figma_connect_publish.yml` runs `figma connect publish` on every push to main that touches `*.figma.tsx`; tokens arrive as a versioned package |
| | c. Drift check | not met | No job compares Figma variables or the Figma library with code; visual regression (`vrt.yml`) compares code with its own snapshots, not with design |
| 7 Documented | a. Use, don't, states, examples per component | partial | 94 `*.docs.json` files hold status, a11y review date, stories and props per component; usage guidance ("when to use, when not") lives on primer.style (not opened). 29 component candidates have no story, most of them internal |
| | b. Documents only what exists | met | `npm run lint:docs` (in CI) builds the docs metadata from the source and checks it |
| 8 Governed | a. Owner | met | `CODEOWNERS`: an engineer reviewers team owns `*`, a design reviewers team owns the legacy theme |
| | b. Versions and notes | met | Changesets (`.changeset/config.json`), `check_for_changeset.yml`, `packages/react/CHANGELOG.md` |
| | c. Change and deviation process | met | `contributor-docs/CONTRIBUTING.md`, `deprecating-components.md`, ADRs (e.g. `adr-019-deprecating-props.md`) |
| | d. Automatic checks on product work | met | `ci.yml` runs ESLint (`eslint-plugin-primer-react`, `jsx-a11y`), Stylelint (`@primer/stylelint-config`), markdown and docs lint on every pull request; `vrt.yml` visual regression; Storybook a11y addon. Whether the Stylelint config forbids raw colors is in the external package (est.) |
| 9 Agent-ready | a. Machine-readable rules with reasons | partial | `.github/copilot-instructions.md`, nine `.github/instructions/*.md`, 30+ `.agents/skills/`. Some rules give reasons (the CSS `:has()` rule explains the Safari freeze it prevents); most are bare instructions |
| | b. Agents can reach components | met | `packages/mcp` is a Primer MCP server with `list_components`, `get_component`, `get_component_usage_guidelines`, `find_tokens`, `lint_css` and more; `.mcp.json` wires it in |
| | c. Audit on agent output | partial | `lint_css` in the MCP and the PR lint catch raw values; `component-api-health` grades component APIs nightly with an agent. No check aimed at look-alike components in agent-written UI |
| | d. Corrections become rules | met | The `:has()` incident became a Stylelint rule, an instructions file with the reason, and a required disable comment; deprecations go through ADRs |
| 10 Measured | a. Adoption and deviation measured | partial | `codescan.yml` sends per-component counts (CSS module lines, remaining styled-system usage) to a metrics service hourly; `migration-status.yml` tracks a migration |
| | b. Impact measured | unknown | Nothing in the repo measures speed, consistency or accessibility regressions over time |
| | c. Roadmap changes from data | unknown | Not visible in the repo |
| | d. Survives owner change | met (est.) | Team ownership, written process, release conductor rotation (`assign_release_conductor.yml`) |

## Gap to the next level

**To reach 6:** 6a, a sentence in `contributor-docs/` (or the README) naming code as the source of truth for components and `@primer/primitives` as the source for tokens, with Figma generated or mapped from them; 6c, a scheduled check that compares the Figma library with code and reports differences.

**To reach the target (10):** then 7a, usage guidance per component reachable from the repo (or confirmed on primer.style); 9a, reasons on the remaining agent rules; 9c, an audit for look-alike components in agent output; 10b–c, an impact measure and one roadmap decision traced to it.

**Done when:** the source of truth is written down, a drift report runs on a schedule, and every core component's docs entry carries usage and do/don't guidance.

## Top three next steps

1. **Add a design–code drift check.** A scheduled job that lists components with Code Connect vs components exported from `packages/react/src/index.ts`, and compares Figma variable names with `@primer/primitives`. It closes 6c and is cheap: the Code Connect files and the MCP's `find_tokens` already give both lists.
2. **Write the source of truth down.** One paragraph in `contributor-docs/CONTRIBUTING.md`: code for components, primitives for tokens, Figma mapped through Code Connect. Closes 6a and lifts the score to 6 together with step 1.
3. **Give agent rules their reasons.** Add a "why" line to each rule in `.github/instructions/` and `copilot-instructions.md`, as the CSS file already does. Agents follow rules with reasons more reliably, and it moves 9a to met.

## What would change this score

- Opening primer.style would confirm or fail 1 and 2 and could raise 7a to met; if the usage guidance is complete there, the score is still 5 (6 is the gap), but the partials shrink.
- A drift check elsewhere (in the Figma plugin workflow or the primitives repo) would meet 6c; with 6a written, the score would rise to 6, and to 8 if primer.style also meets 7a.
- The `@primer/stylelint-config` rules decide whether 8d's raw-value check is real; they are outside this repo.
