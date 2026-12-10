# Design-system levels: the rubric

The scale this skill scores against. It follows Caleb Sylvest's article [What level is your design system?](https://calebsylvest.com/writing/what-level-is-your-design-system/) (2026-12-08). The level names, the cumulative rule and the one-page checks come from the article; the detection signals (how each check shows up in a repo or a Figma file) are this skill's own and are marked **(skill)** where they go past the article. Update this file when the article changes; the skill reads it on every run.

## The rule

- A system is at level **N** when every check of levels 1 through N is met. Evidence decides each check. **Unknown counts as not met.**
- Levels above N with some checks met are written as partials: `3 (partial 5, 9)`. Partials never raise the score. They show where work already exists above the gap.
- A score made without reading the files (from memory, a screenshot, a conversation) is an estimate: write `est.` beside it and say what would confirm it.
- A level lapses when its evidence does: tokens the screens stopped using, docs for components that no longer exist.
- The number isn't a grade. A higher level isn't better; the right level is the **target**, set by the factors at the end of this file.

Levels 1–4 are the design side, 5–8 code and process, 9–10 agents and outcomes. The ladder scores artifacts and the practice around them, not team size or funding; the organizational side shows up only at 8 and 10.

## Evidence rules (skill)

- **Read before you mark.** A file the scanner lists is a candidate, not a verdict. Open it.
- **In scope:** the repo, plus anything the repo links to that you actually opened (a docs site, a brand page, a Figma file through the Figma MCP). Evidence that is only linked, not opened, makes the check `met (est.)`, and the whole score becomes `est.`
- **Library repos.** When the repo is a component library whose products live elsewhere, checks about the product (2, 4c, 5c) are scored from the consumers you can see (examples, apps in the monorepo, linked sites). If you can't see any, the check is unknown, so not met, and the report says which consumer would confirm it.
- **Code-first projects.** Built pages count as level 2, CSS custom properties or a theme config as level 3, coded components as level 4. With no design file by choice, 5b is met when there is no design-side copy of the components, or any copy is generated from code; level 6 is met when code is **named in writing** as the single source and any design-side copy is generated from it.
- **Raw values that don't count against 3c:** breakpoints in `@media` queries, image `sizes` attributes and 1px hairlines, each only when the reference lists it with its reason; `var()` fallbacks that equal the token's value; masks and gradients that are transparency rather than color. Colors, type sizes, spacing, radius and shadow never qualify.
- **Tokens format.** Any named form meets 3a and 5a (CSS custom properties, a theme config, SCSS variables, a tokens file). For 6a, a [W3C Design Tokens Community Group](https://www.designtokens.org/TR/2025.10/format/) file (`*.tokens.json`, `$value`/`$type`) is the default token source; another format meets it when the project says why.
- **Accessibility in 8d:** checks run against the target the project records (in DESIGN.md or its docs), [WCAG 2.2](https://www.w3.org/TR/WCAG22/) AA when none is recorded.
- **Apply only what applies.** 4a asks for inputs only where the product has forms; 4b asks for states only where they make sense. A component built only to tick a box is a liability, not evidence.

## The ten levels

Each level lists its checks (all must hold), the signals that show them in **code** and in **Figma**, the evidence a report must quote, and what partial looks like.

### 1. Reference

A written source says what the brand looks like.

| Check | Code signals | Figma signals | Evidence required |
|---|---|---|---|
| 1. A written guide with logo, color values and typefaces (ideally imagery and voice too) that people cite | `DESIGN.md`, `BRAND.md`, `brand/`, a style-guide page or PDF in the repo or linked from the README; a `README` section naming colors and fonts | A cover or "Foundations" page with logo, color swatches and type specimens | The file path or URL, and which of logo / colors / typefaces it covers |

**Partial:** values live only in old project files, in code, or in someone's head. A token file is not a guide: it says what the values are, not what the brand is.

### 2. Designed

Real screens or built pages exist in that style.

| Check | Code signals | Figma signals | Evidence required |
|---|---|---|---|
| 2. The main screens exist as designs (or built pages, for a code-first project) and follow the guide | Route or page files (`app/`, `pages/`, `routes/`, `src/pages/`), example apps, a live site linked from the README | Pages and top-level frames named as screens (`get_metadata`) | The list of main screens, and any that are off-guide |

**Partial:** one hero mockup, or screens that each invent their own values. **Signal for 2b:** compare the guide's values with what the pages use; with no guide, 2b is unknown.

### 3. Defined

Color, type, spacing and radius are named once, and designs use the names.

| Check | Code signals | Figma signals | Evidence required |
|---|---|---|---|
| 3a. Color, type, spacing (and radius, shadow if used) are named | CSS custom properties, `*.tokens.json`, a Style Dictionary or Tokens Studio config, `tailwind.config` theme, SCSS variables, a tokens package dependency | Variables and collections (`get_variable_defs`), text and effect styles | The token source and which categories it covers |
| 3b. Names say purpose, not only the value | `--text-muted`, `--bgColor-danger`, `--border` over `--gray-500` alone; a semantic layer that references a raw palette | Semantic collection aliasing a primitive one (`color/text/muted` → `gray/500`) | Three example names from the semantic layer |
| 3c. No stray raw values in designs | Few bare hex/rgb literals outside token files; few Tailwind arbitrary values (`p-[13px]`, `bg-[#fff]`) | Fills, strokes, text and spacing bound to variables or styles; few unbound values | The raw-value count, the worst files, and a judgment on whether they're stray |

**Partial:** a palette exists while screens use hex codes; type sizes off the scale. **Human judgment:** how many semantic jobs the system needs; too few forces unrelated uses to share a value, too many hides the right name.

### 4. Componentized

Reusable components with variants and states, built from the names, and screens assembled from them.

| Check | Code signals | Figma signals | Evidence required |
|---|---|---|---|
| 4a. A library of core components (button, input where forms exist, card, navigation) on level-3 names | `components/`, `ui/`, `src/<Component>/<Component>.tsx`; components styled with tokens, not literals | A library page or file with published components (`search_design_system`, `get_libraries`) | Component count and the core ones found |
| 4b. Variants and states where they apply | `variant`/`size` props, `cva()`, state styles (`:hover`, `:focus-visible`, `disabled`, `aria-invalid`, loading, empty, error) | Component sets with variant properties for state and size | One component's variants and states, listed |
| 4c. Screens are assembled from components | Pages import the components instead of restyling local markup | Screens built from instances, few detached copies (`get_metadata`) | Share of pages that import the library, or instances vs detached |

**Partial:** a library exists while screens use detached copies or local restyles; only the default state is built.

### 5. Coded

The same tokens and components exist in code, and the product is built from them.

| Check | Code signals | Figma signals | Evidence required |
|---|---|---|---|
| 5a. Tokens in code | As 3a, in the repo or as a package dependency | — | Path or package |
| 5b. Coded components match designed ones (variants and states) | Component props mirror the Figma variant properties; Code Connect files map them | Variant properties in the library match the coded props | One component compared side by side, or the code-first rule |
| 5c. The shipped product uses them | Product pages import the components and tokens; little local styling that a component could replace | — | Pages or consumers that import the library |

**Partial:** tokens in code while components restyle themselves locally; the code library and the design file disagree.

### 6. Synced

One side is the named source of truth, and tooling carries changes to the other.

| Check | Code signals | Figma signals | Evidence required |
|---|---|---|---|
| 6a. One side is named, in writing, as the source of truth for tokens and for components | A sentence in README, DESIGN.md, CONTRIBUTING or an ADR; DTCG token files the CSS is generated from | Variables with code syntax set; a note in the file naming the source | The quoted sentence and where it is |
| 6b. Changes flow by tooling, not retyping | Style Dictionary or a token build step; Code Connect (`*.figma.tsx`, `figma.config.json`) published in CI; a code-to-Figma push | Variables code syntax; Code Connect mappings (`get_code_connect_map`) | The tool and the job or script that runs it |
| 6c. A check finds drift between the two sides | A script or CI job comparing exported Figma variables with code tokens, or Code Connect coverage with the component list | Variables compared against the code's token file | The check, and its last output if there is one |

**Partial:** the same names on both sides kept in step by hand. Figma describes the link as a spectrum from loose (shared names) to tight (Code Connect and variables code syntax); level 6 is the tight end ([Figma, Schema 2025 recap](https://www.figma.com/blog/schema-2025-design-systems-recap/)).

### 7. Documented

A reference says when to use each piece and when not to.

| Check | Code signals | Figma signals | Evidence required |
|---|---|---|---|
| 7a. Foundations and each component in use are covered: purpose, when to use and not, default variant, states, a good and a bad example | Storybook with docs pages, `*.docs.json`/`*.mdx` per component, a docs site, DESIGN.md sections | Description fields on components, documentation frames next to each component | Coverage: components with an entry vs components in use; one entry checked for the five parts |
| 7b. It documents only what exists | Every documented component and variant has code | Every documented variant exists in the library | Any documented-but-missing pieces |

**Partial:** a README that lists colors; docs for components nobody built. A documented variant that doesn't exist misleads agents more than a missing doc.

### 8. Governed

An owner, versions, a change process, and automatic checks.

| Check | Code signals | Figma signals | Evidence required |
|---|---|---|---|
| 8a. A named owner | `CODEOWNERS`, a maintainer line in README | Library file owner, a named team | The owner |
| 8b. Versions with release notes | `CHANGELOG.md`, changesets, tagged releases | Library publish history with descriptions | The latest entry |
| 8c. A written way to propose, approve and deprecate changes, including product deviations | `CONTRIBUTING.md`, ADRs, a deprecation guide | A contribution page in the file | The doc path |
| 8d. Automatic checks on product work: raw values, contrast and accessibility | Stylelint rules that forbid raw colors, an ESLint design-system plugin, `jsx-a11y`, axe or Storybook a11y tests, visual regression in CI | A lint plugin run on the file, or a checks workflow | The rules and the CI job that runs them on pull requests |

**Partial:** versions without notes; changes merged without a decision; checks that run only when someone remembers. Governance criteria follow [NN/g's design-system maturity framework](https://www.nngroup.com/articles/design-system-maturity/) and [Sparkbox's maturity model](https://sparkbox.com/foundry/design_system_maturity_model).

### 9. Agent-ready

Agents build from the system by default, and corrections become rules.

| Check | Code signals | Figma signals | Evidence required |
|---|---|---|---|
| 9a. Machine-readable tokens and rules where agents look, each rule with its reason | `DESIGN.md` ([Google Labs format](https://github.com/google-labs-code/design.md)), `AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, `.github/instructions`, `.claude/skills` with design rules that say why | Variable descriptions and code syntax; a rules page agents are pointed at | The files and two rules quoted with their reasons |
| 9b. Agents can reach the real components | The library in the repo, or an MCP server (`.mcp.json`, a design-system MCP package) | The Figma MCP and Code Connect | How an agent gets a component's API and examples |
| 9c. An audit on agent output catches invented values and look-alike components | A review skill, lint run on agent PRs, an agentic review workflow, a script that reads files rather than screenshots | A script that checks bindings across the whole file | The audit and what it checks |
| 9d. Corrections become rules, and a check where possible | ADRs or rule files that cite the incident; lint rules added after a bug | Rules pages updated with dated corrections | One correction traced to its rule (and check) |

**Partial:** rules exist but agents aren't pointed at them; no audit, so stray values are found by eye. zeroheight's AI-readiness test is whether the system is "the default context that AI tools build from" ([zeroheight maturity](https://zeroheight.com/maturity)).

### 10. Measured

Adoption, deviations and impact are measured, and the system changes because of them.

| Check | Code signals | Figma signals | Evidence required |
|---|---|---|---|
| 10a. Adoption and deviation measured | Usage scanners (`react-scanner`, custom scripts), metrics jobs, migration trackers | Library analytics (insertions, detachments) | The measure and its latest value |
| 10b. Impact measured (speed, consistency, accessibility regressions) | Dashboards or reports in the repo | — | The measure |
| 10c. The roadmap changes because of the data | Issues, ADRs or roadmap entries that cite a measurement | — | One decision traced to a number |
| 10d. It survives a change of owner | Process and docs good enough that a new owner keeps it running; more than one maintainer | — | Who else maintains it |

**Partial:** numbers collected once for a presentation, with no decision traced to them.

## Picking a target

The target is a separate decision from the score. These factors move it:

| Factor | Pushes the target up | Pushes it down |
|---|---|---|
| Surfaces | Several products, sites or platforms | One site |
| Who builds from it | Several people, or agents generating pages and components | One person, by hand |
| Change rate | New pages are routine | Built once, rarely touched |
| Cost of a mistake | A wide audience, regulated content, many teams relying on one change | A small site where an error is cheap to fix |
| Platform | You control the code | A hosted builder limits what you can code or sync |

Starting points from the article, which it says nobody has measured: a site on a hosted builder, 3 or 4; a one-person coded site, 5; a coded site where agents build pages, 6, with some level-9 rules written early; a system shared across several products or a team, 8; 10 only for a system with many consumers. A project with no interface has no target; say so instead of scoring a gap.

Rules for agents can be written at level 3 or 4, and usually should be, but they score as partial 9 until the levels below hold: an agent following rules over tokens the screens don't use still drifts. Level 3 is the cheapest level to close, and everything above depends on it.

## Other maturity models

Where they disagree with this ladder, the article keeps one line for the score and records unevenness as partials: [Sparkbox](https://sparkbox.com/foundry/design_system_maturity_model) (four stages), [NN/g](https://www.nngroup.com/articles/design-system-maturity/) (six dimensions scored 1–5), [zeroheight](https://zeroheight.com/maturity) (Sparkbox's stages on six axes, including AI readiness), and [Brad Frost](https://bradfrost.com/blog/post/the-design-system-ecosystem/) on coded components as the source of truth.
