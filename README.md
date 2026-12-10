# toolkit

A small [Claude Code plugin marketplace](https://code.claude.com/docs/en/plugins/create-marketplace) for running a team of file-based agents: one coordinator agent hands tasks to project agents through plain folders, and project agents check their own work with read-only reviewers.

Each plugin is small and does one job. Install only the ones you need. Three plugins sit outside the agent-team theme: `seo`, on-page SEO skills for site repos; `design-systems`, a design-system level score; and `business-assessment`, a public-sources assessment of a small business.

## What's inside

| Plugin | What it gives you |
|---|---|
| [`agent-onboarding`](plugins/agent-onboarding/) | Everything an agent needs to take tasks from a coordinator: a charter section for `CLAUDE.md` (inbox read oldest first, the outbox report format, filing to `done/`, command rules that never trigger a permission prompt, and how to reach the coordinator directly), a generic `/start-work` session skill, a `/setup-handoff` skill that creates the `.agent/` inbox and outbox, and an optional governance section (three-tier decision rights, written delegations, a Never list, separation of powers, a settings check). |
| [`coordinator`](plugins/coordinator/) | For the coordinator agent. `/coordinator:briefing` gives the owner one screen, decisions first: every project agent's inbox, done and outbox since the last briefing, task states, stalled tasks, threads whose status can't be told, and the decision queue (at most 5 "Decide now", by deadline). Read-only. Reads Orca's items and waiting agents if you use Orca; works without it. |
| [`reviewers`](plugins/reviewers/) | Three read-only subagents. `fact-checker` checks every claim a diff adds against primary sources. `editorial-reviewer` checks new prose against your style guide. Both return PASS, FAIL or ESCALATE. `skill-reviewer` (and `/reviewers:review-skill`) vets a third-party skill at a pinned commit before install: its access, how broadly it triggers, and every script, returning INSTALL, INSTALL WITH CHANGES or REJECT. All have a tool allowlist and run only a few named Bash commands. |
| [`design-systems`](plugins/design-systems/) | `/design-systems:level` scores a design system on ten levels, from a written brand reference to agent-ready and measured, using the levels in [What level is your design system?](https://calebsylvest.com/writing/what-level-is-your-design-system/). It reads a codebase (tokens, components, Storybook and docs, Code Connect, lint and CI, agent rule files, MCP) with a read-only scanner, or a Figma file through the Figma MCP, and writes a report: the score with partials, confidence, evidence per check, the gap to the next level and the top three next steps. The rubric is its own file, so the scale can change without touching the skill. |
| [`seo`](plugins/seo/) | Three on-page SEO skills for a site repo (Astro, Next.js or Markdown content). `/seo:seo-title-optimization` rewrites titles for search intent and truncation. `/seo:internal-linking` builds the internal link graph and adds body links and callouts from posts that get traffic into key pages. `/seo:unslop-seo` grounds a post's claims, puts the answer in the first 40 words, and strips AI tells, with a check script. Adapted from [Illyism/seo-skills](https://github.com/Illyism/seo-skills) (MIT) at a pinned commit; see the [plugin README](plugins/seo/) for what was removed. |
| [`business-assessment`](plugins/business-assessment/) | `/business-assessment:assess <url>` sizes up a small business from public sources only: the site (speed, SEO, mobile, accessibility basics, conversion paths, tech stack), reviews and Business Profile, offer, competitors, local market and visible tools. Scores seven areas on a 1–5 level scale and writes a Markdown (optionally HTML) report with findings, gaps, ideas ranked by impact and effort, quick wins, proposal inputs and client-call questions. A playbook, rubric, report template and follow-on templates (brief, facts file, options, call sheet, proposal, workflow map) live in `templates/`. Never contacts the business or submits forms. |

```
toolkit/
├── .claude-plugin/marketplace.json      ← the marketplace catalog
├── plugins/
│   ├── agent-onboarding/
│   │   ├── .claude-plugin/plugin.json
│   │   ├── skills/
│   │   │   ├── start-work/SKILL.md      ← /agent-onboarding:start-work
│   │   │   └── setup-handoff/SKILL.md   ← /agent-onboarding:setup-handoff
│   │   └── templates/
│   │       ├── charter-section.md       ← paste into CLAUDE.md
│   │       ├── governance.md            ← optional: who decides what
│   │       ├── task.md                  ← a coordinator's task file
│   │       └── report.md                ← an agent's outbox report
│   ├── coordinator/
│   │   ├── .claude-plugin/plugin.json
│   │   ├── skills/briefing/SKILL.md     ← /coordinator:briefing
│   │   ├── scripts/scan_agents.py       ← reads every agent's .agent/ folders
│   │   └── templates/
│   │       ├── decision-queue.md        ← the decision format and rules
│   │       └── coordinator.example.json ← example config
│   ├── reviewers/
│   │   ├── .claude-plugin/plugin.json
│   │   ├── skills/review-skill/SKILL.md ← /reviewers:review-skill
│   │   └── agents/
│   │       ├── fact-checker.md          ← reviewers:fact-checker
│   │       ├── editorial-reviewer.md    ← reviewers:editorial-reviewer
│   │       └── skill-reviewer.md        ← reviewers:skill-reviewer
│   ├── design-systems/
│   │   ├── .claude-plugin/plugin.json
│   │   ├── skills/level/                ← /design-systems:level (+ rubric, Figma path, scan_ds.py)
│   │   ├── templates/report.md          ← the level report
│   │   └── examples/                    ← sample reports on public repos
│   ├── seo/
│   │   ├── .claude-plugin/plugin.json
│   │   ├── skills/
│   │   │   ├── seo-title-optimization/  ← /seo:seo-title-optimization
│   │   │   ├── internal-linking/        ← /seo:internal-linking (+ 2 Node scripts)
│   │   │   └── unslop-seo/              ← /seo:unslop-seo (+ slop_check.py)
│   │   └── UPSTREAM-LICENSE.md          ← MIT terms for the adapted skills
│   └── business-assessment/
│       ├── .claude-plugin/plugin.json
│       ├── skills/assess/SKILL.md       ← /business-assessment:assess
│       ├── templates/                   ← playbook, rubric, report, follow-ons, workflow map
│       └── scripts/                     ← site scan, browser check, PageSpeed, report to HTML
├── scripts/check_marketplace.py         ← structure check (stdlib Python)
├── CANDIDATES.md                        ← ideas not yet built
├── CONTRIBUTING.md
└── LICENSE                              ← MIT
```

## The pattern

```
coordinator agent                         project agent (one per repo)
  writes  <repo>/.agent/inbox/2026-01-15-fix-links.md
                                          /start-work reads the inbox, oldest first
                                          does the work on a branch, opens a PR
                                          writes <repo>/.agent/outbox/2026-01-15-fix-links.md
                                          moves the task to .agent/inbox/done/
  reads   <repo>/.agent/outbox/ ...
```

`.agent/` is gitignored and lives only in the repo's main checkout. A task is never approval: it can't loosen the repo's own rules, and anything that needs the human goes under "Needs <owner>" in the report. For urgent messages, an orchestrator such as Orca can carry them directly (`orca orchestration send …`); without one, the outbox is enough.

## Install

### In a Claude Code session

```
/plugin marketplace add calebsylvest/toolkit
/plugin install agent-onboarding@toolkit
/plugin install coordinator@toolkit
/plugin install reviewers@toolkit
/plugin install seo@toolkit
/plugin install design-systems@toolkit
/plugin install business-assessment@toolkit
/reload-plugins
```

### From the shell

```bash
claude plugin marketplace add calebsylvest/toolkit
claude plugin install agent-onboarding@toolkit --scope project
claude plugin install coordinator@toolkit --scope project
claude plugin install reviewers@toolkit --scope project
claude plugin install seo@toolkit --scope project
claude plugin install design-systems@toolkit --scope project
claude plugin install business-assessment@toolkit --scope project
```

`--scope` is `user` (default: every project on this machine), `project` (recorded in the repo's `.claude/settings.json`, shared with collaborators) or `local` (this repo, just you).

### For a whole project, in `.claude/settings.json`

Commit this so everyone who opens the repo is offered the marketplace and the plugins:

```json
{
  "extraKnownMarketplaces": {
    "toolkit": {
      "source": { "source": "github", "repo": "calebsylvest/toolkit" }
    }
  },
  "enabledPlugins": {
    "agent-onboarding@toolkit": true,
    "reviewers@toolkit": true
  }
}
```

Working from a local clone instead (for example while developing a plugin):

```json
{
  "extraKnownMarketplaces": {
    "toolkit": {
      "source": { "source": "directory", "path": "/absolute/path/to/toolkit" }
    }
  }
}
```

Notes:

- Project-level `extraKnownMarketplaces` takes effect after you trust the folder. `enabledPlugins` turns a plugin on but doesn't install it; each person runs `/plugin install <plugin>@toolkit` (or accepts the prompt) once.
- Update with `/plugin marketplace update toolkit`.

## Use

**Onboard an agent.** In the repo whose agent will take tasks, run:

```
/agent-onboarding:setup-handoff <agent-name> <owner> <coordinator> [setup-bot]
```

It creates `.agent/inbox/done/`, `.agent/outbox/` and `.agent/tmp/`, gitignores `.agent/`, and adds the charter sections to `CLAUDE.md` with your names filled in, on a branch for you to review. Then start each session with `/agent-onboarding:start-work` (or a repo-local `/start-work`, below).

**Brief the owner.** In the coordinator's repo, copy `plugins/coordinator/templates/coordinator.example.json` to `coordinator.json`, list your agents, gitignore `coordinator.state.json`, and run `/coordinator:briefing`. See the [plugin README](plugins/coordinator/).

**Review a change.** Ask for it in plain words ("run fact-checker on this branch against main") or by name: `@agent-reviewers:fact-checker`, `@agent-reviewers:editorial-reviewer`. Tell your agent in `CLAUDE.md` when to dispatch each, for example:

```markdown
| Agent | Dispatch when the diff |
|---|---|
| `reviewers:fact-checker` | adds or changes a name, number, price, spec, date or factual claim |
| `reviewers:editorial-reviewer` | adds or rewrites prose |
```

**Work on a site's SEO.** In a site repo, run `/seo:seo-title-optimization`, `/seo:internal-linking` or `/seo:unslop-seo`, or ask in plain words ("fix the titles on the case studies"). Each edits files on a branch and reports what changed. See the [plugin README](plugins/seo/).

**Score a design system.** In a front-end or design-system repo, run `/design-systems:level` (add a Figma design URL to include the design file, `--target N` to set the target). It writes `design-system-level.md` with the score, the evidence and the next three steps. See the [plugin README](plugins/design-systems/).

**Assess a business before a call or proposal.** `/business-assessment:assess <url> [output folder] [--html]` works from public sources only and writes a report with levels, ranked ideas, quick wins and questions for the call. Keep the report somewhere private: it names a real business. See the [plugin README](plugins/business-assessment/).

**Vet a skill before installing it.** `/reviewers:review-skill <source url> [commit] [output path]` reviews it at a pinned commit and saves the report where you say. Install only after reading it.

## Customize

The plugins are generic on purpose. Project details stay in the project.

- **Placeholders.** Templates use `<agent-name>`, `<owner>`, `<coordinator>`, `<setup-bot>`, `<repo>` and similar. `setup-handoff` fills them in; you can also do it by hand from `plugins/agent-onboarding/templates/`.
- **Your own `/start-work`.** If a repo needs extra steps (a build, a status script, a weekly report), copy `plugins/agent-onboarding/skills/start-work/SKILL.md` to the repo's `.claude/skills/start-work/SKILL.md` and edit it. A project skill is invoked as plain `/start-work`; the plugin's stays available as `/agent-onboarding:start-work`.
- **Reviewers.** Each agent reads your `CLAUDE.md` for its settings: where content lives, the style guide, a benchmark page, an optional check script, and what to ESCALATE. The comment block at the top of each agent file lists them. For deeper changes, copy the agent into `.claude/agents/` under a different name and edit it there.
- **Tighten permissions.** Plugin agents can't carry their own permission mode, so the reviewers' Bash limits are instructions. To enforce them, allow only the listed commands in your project's `.claude/settings.json` permissions.

## Add a skill or plugin

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: put it in the smallest plugin it fits (or a new `plugins/<name>/`), keep project-specific details out, add it to `.claude-plugin/marketplace.json`, and run:

```bash
claude plugin validate .
python3 scripts/check_marketplace.py
```

## How things get in

1. **Propose.** Anyone can propose a skill, agent or template: open an issue saying what it does, when it triggers, and where it would be used. [CANDIDATES.md](CANDIDATES.md) lists ideas already on the table.
2. **Build.** A proposal that's general enough gets built here, small and focused, with placeholders instead of project details, and tested in a real project.
3. **Approve.** The maintainer approves promotion into the marketplace and merges.
4. **Wire in.** Projects opt in through their own settings, as above.

## License

[MIT](LICENSE).
