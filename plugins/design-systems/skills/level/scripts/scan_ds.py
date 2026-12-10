#!/usr/bin/env python3
"""Gather design-system evidence from a codebase (standard library only).

Usage:  python3 scan_ds.py <repo-root> [--json]

It walks the repo once (skipping dependencies and build output) and prints a
Markdown inventory of what it found for each level of the rubric: token files
and CSS custom properties, component folders, stories and docs, Code Connect
files, lint and CI checks, changelogs and owners, and agent-facing files.

It only finds candidates. It never scores: the skill reads the files it lists
and decides each check against references/rubric.md. Paths are printed
relative to the repo root, so the output can go into a report as-is.
"""

import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", "dist", "build", "out", ".next", ".nuxt", ".svelte-kit",
    ".turbo", ".cache", "coverage", "vendor", ".venv", "venv", "__pycache__",
    "storybook-static", ".vercel", ".netlify", "target", "Pods", ".yarn",
}
MAX_BYTES = 400_000  # skip reading files bigger than this (minified bundles, fixtures)

CODE_EXT = {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro", ".mjs", ".cjs"}
STYLE_EXT = {".css", ".scss", ".sass", ".less", ".pcss"}
DOC_EXT = {".md", ".mdx"}
UI_EXT = {".jsx", ".tsx", ".vue", ".svelte", ".astro"}
PASCAL = re.compile(r"^[A-Z][a-z0-9]+(?:[A-Z][a-z0-9]*)*$")
DEP_HINT = re.compile(r"storybook|style-dictionary|tokens|primitives|stylelint|eslint-plugin|axe|chromatic|figma|code-connect|changeset|playwright|jsx-a11y|cva|class-variance|tailwind|vanilla-extract|stitches|styled|mcp")

HEX = re.compile(r"(?<![\w&])#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b")
RGB = re.compile(r"\b(?:rgba?|hsla?|oklch|oklab)\(\s*\d")
VAR_DEF = re.compile(r"(--[A-Za-z0-9_-]+)\s*:")
TW_ARBITRARY = re.compile(r"\b[a-z]+(?:-[a-z]+)*-\[(?:#|\d+(?:\.\d+)?(?:px|rem|em)\b)")
VAR_USE = re.compile(r"var\(\s*--[A-Za-z0-9_-]+")
SCSS_VAR_DEF = re.compile(r"^\s*\$([A-Za-z0-9_-]+)\s*:", re.M)
DTCG = re.compile(r'"\$value"\s*:')
LEGACY_TOKEN = re.compile(r'"value"\s*:')
IMPORT_COMPONENTS = re.compile(r"""from\s+['"][^'"]*(?:components?|ui|design-system|@primer|@[\w-]+/ui)[^'"]*['"]""")
VARIANT_HINT = re.compile(r"\b(?:variants?|cva\(|tv\(|size\s*[:=]|intent\s*[:=])")
STATE_HINT = re.compile(r"\b(?:disabled|loading|aria-invalid|:hover|:focus-visible|:active|error|empty|selected|pressed)\b")
REASON_HINT = re.compile(r"\b(?:because|so that|why:|reason:|otherwise)\b", re.I)
DESIGN_RULE_HINT = re.compile(r"\b(?:token|design system|component|color|spacing|typography|DESIGN\.md|raw (?:hex|value|color))\b", re.I)

SEMANTIC_WORDS = (
    "text", "fg", "bg", "background", "surface", "border", "muted", "subtle", "primary",
    "secondary", "accent", "danger", "error", "success", "warning", "info", "attention",
    "focus", "disabled", "emphasis", "canvas", "overlay", "link", "brand", "on-",
)
RAW_SCALE = re.compile(r"(?:gray|grey|red|blue|green|yellow|orange|purple|pink|teal|neutral|slate|zinc)[-_.]?\d{2,3}\b")
CATEGORIES = {
    "color": re.compile(r"colou?r|fg|bg|background|border-color|fill|stroke", re.I),
    "type": re.compile(r"font|text-size|typography|line-height|letter", re.I),
    "spacing": re.compile(r"space|spacing|gap|padding|margin|stack|inset", re.I),
    "radius": re.compile(r"radius|rounded|corner", re.I),
}


def rel(root, path):
    return str(path.relative_to(root))


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            yield Path(dirpath) / name


def read(path):
    try:
        if path.stat().st_size > MAX_BYTES:
            return ""
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def scan(root):
    root = Path(root).resolve()
    f = defaultdict(list)          # finding kind -> list of paths
    counts = Counter()
    var_defs = Counter()           # css custom property names defined
    scss_defs = Counter()
    component_dirs = Counter()
    stories_for = set()
    raw_by_file = Counter()
    pages = []
    pages_importing = 0
    agent_rule_files = []

    for path in walk(root):
        name = path.name
        low = name.lower()
        r = rel(root, path)
        parts = [p.lower() for p in Path(r).parts]
        ext = path.suffix.lower()

        # ---- Level 1: reference / brand guide
        if re.search(r"brand|style-?guide|identity", low) and ext in DOC_EXT | {".pdf", ".html"}:
            f["brand_guide"].append(r)
        if re.match(r"logo.*\.(svg|png|pdf)$", low):
            f["logo"].append(r)

        # ---- Level 3: tokens
        if low.endswith((".tokens.json", ".tokens")) or (ext in {".json", ".json5", ".yml", ".yaml"} and ("tokens" in parts or "design-tokens" in parts or low.startswith("tokens"))):
            f["token_files"].append(r)
        if low in {"style-dictionary.config.js", "style-dictionary.config.json", "sd.config.js", "config.json"} and "style-dictionary" in read(path).lower():
            f["token_build"].append(r)
        if low.startswith("style-dictionary") or low in {"$themes.json", "$metadata.json"}:
            f["token_build"].append(r)
        if low.startswith("tailwind.config") or low.startswith("panda.config") or low.startswith("uno.config"):
            f["utility_theme"].append(r)

        # ---- Level 4/5: components, pages
        # A component candidate is a PascalCase UI file under components/ or ui/,
        # or a file named like its folder (src/Button/Button.tsx).
        stem = name.split(".")[0]
        plain = not any(s in low for s in (".stories.", ".test.", ".spec.", ".figma.", ".d.ts", ".docs."))
        is_component = False
        if ext in UI_EXT and plain and stem not in {"index", "page", "layout", "loading", "error"}:
            in_lib = "components" in parts[:-1] or "ui" in parts[:-1]
            named_like_dir = PASCAL.match(stem) and len(parts) > 1 and parts[-2] == stem.lower()
            if in_lib or named_like_dir:
                is_component = True
                component_dirs[stem] += 1
                counts["component_files"] += 1
        if ext in CODE_EXT | {".html", ".md", ".mdx"} and any(p in {"pages", "app", "routes", "views", "screens"} for p in parts[:-1]) and ".test." not in low and ".stories." not in low:
            pages.append(r)

        # ---- Level 6: sync
        if ".figma." in low and ext in CODE_EXT:
            f["code_connect"].append(r)
        if low in {"figma.config.json"}:
            f["code_connect_config"].append(r)
        if ext in CODE_EXT | {".json", ".yml", ".yaml", ".sh"} and re.search(r"figma|token|drift", low) and ("scripts" in parts or ".github" in parts or "script" in parts):
            f["sync_scripts"].append(r)

        # ---- Level 7: docs
        if ".stories." in low:
            f["stories"].append(r)
            stories_for.add(re.split(r"\.stories\.", name)[0].lower())
        if name == ".storybook" or ".storybook" in parts:
            if low.startswith("main."):
                f["storybook_config"].append(r)
        if low in {"design.md", "design-system.md", "designsystem.md"}:
            f["design_md"].append(r)
        is_fixture = "__tests__" in parts or "fixtures" in parts or "__fixtures__" in parts
        if not is_fixture and (low.endswith((".docs.json", ".docs.mdx", ".docs.md")) or (ext in DOC_EXT and stem.lower() in {"usage", "guidelines"})):
            f["component_docs"].append(r)
        if ext in DOC_EXT and any(p in {"docs", "documentation", "guidelines"} for p in parts[:-1]):
            counts["doc_pages"] += 1
            if len(f["doc_samples"]) < 12:
                f["doc_samples"].append(r)

        # ---- Level 8: governance and checks
        if low in {"changelog.md", "history.md", "releases.md"}:
            f["changelog"].append(r)
        if ".changeset" in parts and low == "config.json":
            f["changesets"].append(r)
        if low == "codeowners":
            f["codeowners"].append(r)
        if low in {"contributing.md", "governance.md"} or re.search(r"contribut|governance|deprecat", low) and ext in DOC_EXT:
            f["process_docs"].append(r)
        if low.startswith((".stylelintrc", "stylelint.config")):
            f["stylelint"].append(r)
        if low.startswith((".eslintrc", "eslint.config")):
            f["eslint"].append(r)
        if ".github" in parts and "workflows" in parts and ext in {".yml", ".yaml"}:
            text = read(path).lower()
            hits = [k for k in ("lint", "stylelint", "axe", "a11y", "accessibility", "contrast", "chromatic", "visual", "playwright", "storybook", "test", "changeset", "release") if k in text]
            f["ci_workflows"].append(f"{r} ({', '.join(hits) or 'no check keywords'})")

        # ---- Level 9: agent-facing
        if low in {"agents.md", "claude.md", "gemini.md", ".cursorrules", "copilot-instructions.md", "llms.txt", "llms-full.txt", ".windsurfrules"}:
            agent_rule_files.append(path)
        if (".cursor" in parts and "rules" in parts) or (".github" in parts and "instructions" in parts):
            agent_rule_files.append(path)
        if (".claude" in parts or ".agents" in parts) and ext == ".md":
            if low == "skill.md" or "agents" in parts[:-1] or "commands" in parts[:-1]:
                agent_rule_files.append(path)
        if low in {".mcp.json", "mcp.json"} or (low.endswith(".json") and "mcp" in low and ext == ".json" and len(parts) <= 3):
            f["mcp_config"].append(r)
        if "mcp" in parts and ext in CODE_EXT and len(f["mcp_server_code"]) < 5:
            f["mcp_server_code"].append(r)

        # ---- Level 10: measurement
        if re.search(r"adoption|usage-report|metrics|telemetry|react-scanner|scanner\.config", low):
            f["measurement"].append(r)

        # ---- content scans
        if ext in STYLE_EXT or ext in CODE_EXT or ext == ".json":
            text = read(path)
            if not text:
                continue
            if ext in STYLE_EXT or ext in CODE_EXT:
                for m in VAR_DEF.finditer(text):
                    var_defs[m.group(1)] += 1
                counts["var_uses"] += len(VAR_USE.findall(text))
                if ext in {".scss", ".sass"}:
                    for m in SCSS_VAR_DEF.finditer(text):
                        scss_defs[m.group(1)] += 1
                is_token_source = "token" in r.lower() or "theme" in r.lower() or "primitives" in r.lower()
                if not is_token_source and ".test." not in low and ".stories." not in low:
                    for line in text.splitlines():
                        hits = [m.start() for m in HEX.finditer(line)] + [m.start() for m in RGB.finditer(line)]
                        if not hits:
                            continue
                        var_at = line.find("var(")
                        for pos in hits:
                            if 0 <= var_at < pos:
                                counts["raw_in_var_fallback"] += 1
                            elif "mask" in line.lower():
                                counts["raw_in_mask"] += 1
                            else:
                                raw_by_file[r] += 1
                if ext in CODE_EXT:
                    counts["tailwind_arbitrary_values"] += len(TW_ARBITRARY.findall(text))
                if is_component:
                    if VARIANT_HINT.search(text):
                        counts["components_with_variants"] += 1
                    if STATE_HINT.search(text):
                        counts["components_with_states"] += 1
            if ext == ".json" and r in f["token_files"]:
                if DTCG.search(text):
                    counts["dtcg_token_files"] += 1
                elif LEGACY_TOKEN.search(text):
                    counts["legacy_value_token_files"] += 1
            if r in pages and IMPORT_COMPONENTS.search(text):
                pages_importing += 1

    # Agent rule files: say whether they talk about design and give reasons.
    agent_rules = []
    for path in sorted(set(agent_rule_files)):
        text = read(path)
        agent_rules.append({
            "path": rel(root, path),
            "mentions_design": bool(DESIGN_RULE_HINT.search(text)),
            "has_reasons": bool(REASON_HINT.search(text)),
            "lines": text.count("\n"),
        })

    # Token naming: semantic vs raw scale.
    names = list(var_defs) + [f"${n}" for n in scss_defs]
    semantic = [n for n in names if any(w in n.lower() for w in SEMANTIC_WORDS)]
    raw_scale = [n for n in names if RAW_SCALE.search(n.lower())]
    cats = {c: sum(1 for n in names if rx.search(n)) for c, rx in CATEGORIES.items()}

    # Components with and without stories (by name).
    comp_names = {n.lower() for n in component_dirs}
    with_story = sorted(n for n in comp_names if n in stories_for)
    without_story = sorted(n for n in comp_names if n not in stories_for)

    # package.json facts: the root one, plus relevant dependencies of every
    # package.json up to three folders deep (monorepos keep the system in one).
    pkg = {}
    deps_seen = set()
    for pkg_path in sorted(root.glob("package.json")) + sorted(root.glob("*/package.json")) + sorted(root.glob("*/*/package.json")):
        if any(p in SKIP_DIRS for p in pkg_path.relative_to(root).parts):
            continue
        try:
            data = json.loads(read(pkg_path) or "{}")
        except json.JSONDecodeError:
            continue
        deps = {**data.get("dependencies", {}), **data.get("devDependencies", {}), **data.get("peerDependencies", {})}
        deps_seen.update(d for d in deps if DEP_HINT.search(d))
        if pkg_path.parent == root:
            pkg = {"name": data.get("name"), "version": data.get("version"), "private": data.get("private"), "workspaces": bool(data.get("workspaces"))}
    if deps_seen:
        pkg["relevant_deps"] = sorted(deps_seen)

    total_raw = sum(raw_by_file.values())
    return {
        "root_name": root.name,
        "package": pkg,
        "findings": {k: sorted(set(v)) for k, v in f.items()},
        "counts": dict(counts),
        "tokens": {
            "css_custom_properties_defined": len(var_defs),
            "scss_variables_defined": len(scss_defs),
            "semantic_named": len(semantic),
            "raw_scale_named": len(raw_scale),
            "semantic_examples": sorted(semantic)[:12],
            "raw_scale_examples": sorted(raw_scale)[:8],
            "categories": cats,
            "var_uses": counts["var_uses"],
        },
        "raw_values": {
            "total_outside_token_files": total_raw,
            "files_with_raw_values": len(raw_by_file),
            "top_files": raw_by_file.most_common(10),
        },
        "components": {
            "component_dirs": len(component_dirs),
            "component_files": counts["component_files"],
            "with_stories": len(with_story),
            "without_stories": len(without_story),
            "without_stories_examples": without_story[:15],
            "dir_examples": sorted(component_dirs)[:15],
        },
        "pages": {"count": len(pages), "importing_components": pages_importing, "examples": sorted(pages)[:10]},
        "agent_rules": agent_rules,
    }


def bullet(items, limit=15):
    if not items:
        return "  - none found\n"
    shown = items[:limit]
    more = f"  - ... and {len(items) - limit} more\n" if len(items) > limit else ""
    return "".join(f"  - `{i}`\n" if not isinstance(i, (list, tuple)) else f"  - `{i[0]}`: {i[1]}\n" for i in shown) + more


def markdown(s):
    F = s["findings"]
    t, c, rv, p = s["tokens"], s["components"], s["raw_values"], s["pages"]
    out = [f"# Design-system evidence: {s['root_name']}\n",
           "Candidates only. Read each file before scoring; nothing here is a verdict.\n"]
    if s["package"]:
        out.append(f"**package.json:** `{json.dumps(s['package'])}`\n")
    out.append("## L1 Reference\n- Brand or style guides:\n" + bullet(F.get("brand_guide", [])) + "- Logo files:\n" + bullet(F.get("logo", []), 5))
    out.append(f"## L2 Designed\n- Page or screen files: {p['count']}\n" + bullet(p["examples"], 10))
    out.append("## L3 Defined\n- Token files:\n" + bullet(F.get("token_files", []))
               + f"- DTCG (`$value`) token files: {s['counts'].get('dtcg_token_files', 0)}; legacy `value` token files: {s['counts'].get('legacy_value_token_files', 0)}\n"
               + "- Token build config:\n" + bullet(F.get("token_build", []), 5)
               + "- Utility-CSS theme config:\n" + bullet(F.get("utility_theme", []), 5)
               + f"- CSS custom properties defined: {t['css_custom_properties_defined']} (semantic-named {t['semantic_named']}, raw-scale-named {t['raw_scale_named']}); SCSS variables: {t['scss_variables_defined']}; `var(--…)` uses: {t['var_uses']}\n"
               + f"- Names by category: {json.dumps(t['categories'])}\n"
               + f"- Semantic examples: {', '.join('`'+n+'`' for n in t['semantic_examples']) or 'none'}\n"
               + f"- Raw-scale examples: {', '.join('`'+n+'`' for n in t['raw_scale_examples']) or 'none'}\n"
               + f"- Bare raw color literals outside token/theme files: {rv['total_outside_token_files']} in {rv['files_with_raw_values']} files (plus {s['counts'].get('raw_in_var_fallback', 0)} as `var()` fallbacks and {s['counts'].get('raw_in_mask', 0)} in masks, which usually aren't stray). Top files:\n" + bullet(rv["top_files"], 10)
               + f"- Tailwind arbitrary values with a raw color or size (`p-[13px]`, `bg-[#fff]`): {s['counts'].get('tailwind_arbitrary_values', 0)}\n")
    out.append(f"## L4 Componentized\n- Component candidates: {c['component_dirs']} names in {c['component_files']} files\n"
               + f"- Component files mentioning variants: {s['counts'].get('components_with_variants', 0)}; mentioning states: {s['counts'].get('components_with_states', 0)}\n"
               + "- Names (first 15):\n" + bullet(c["dir_examples"], 15))
    out.append(f"## L5 Coded\n- Page files importing from a components/ui package: {p['importing_components']} of {p['count']}\n")
    out.append("## L6 Synced\n- Code Connect files (`*.figma.tsx` and similar):\n" + bullet(F.get("code_connect", []), 10)
               + "- Code Connect config:\n" + bullet(F.get("code_connect_config", []), 3)
               + "- Sync or drift scripts:\n" + bullet(F.get("sync_scripts", []), 10))
    out.append("## L7 Documented\n- DESIGN.md:\n" + bullet(F.get("design_md", []), 5)
               + "- Storybook config:\n" + bullet(F.get("storybook_config", []), 3)
               + f"- Story files: {len(F.get('stories', []))}; component names with a story: {c['with_stories']}; without: {c['without_stories']}\n"
               + "- Components without a story (examples):\n" + bullet(c["without_stories_examples"], 15)
               + f"- Per-component doc files (`*.docs.json`, `*.docs.mdx`, usage pages): {len(F.get('component_docs', []))}\n" + bullet(F.get("component_docs", []), 5)
               + f"- Doc pages under docs/: {s['counts'].get('doc_pages', 0)}\n" + bullet(F.get("doc_samples", []), 12))
    out.append("## L8 Governed\n- Changelog:\n" + bullet(F.get("changelog", []), 5)
               + "- Changesets:\n" + bullet(F.get("changesets", []), 3)
               + "- CODEOWNERS:\n" + bullet(F.get("codeowners", []), 3)
               + "- Process docs (contributing, governance, deprecation):\n" + bullet(F.get("process_docs", []), 8)
               + "- Stylelint config:\n" + bullet(F.get("stylelint", []), 5)
               + "- ESLint config:\n" + bullet(F.get("eslint", []), 5)
               + "- CI workflows (check keywords found):\n" + bullet(F.get("ci_workflows", []), 20))
    rules = s["agent_rules"]
    rule_lines = [f"`{a['path']}` ({a['lines']} lines; design rules: {'yes' if a['mentions_design'] else 'no'}; reasons: {'yes' if a['has_reasons'] else 'no'})" for a in rules]
    more_rules = f"  - ... and {len(rule_lines) - 25} more (`--json` lists all)\n" if len(rule_lines) > 25 else ""
    out.append(f"## L9 Agent-ready\n- Agent rule files and skills ({len(rule_lines)}):\n" + ("".join(f"  - {l}\n" for l in rule_lines[:25]) + more_rules or "  - none found\n")
               + "- MCP config:\n" + bullet(F.get("mcp_config", []), 5)
               + "- MCP server code:\n" + bullet(F.get("mcp_server_code", []), 5))
    out.append("## L10 Measured\n- Adoption or metrics files:\n" + bullet(F.get("measurement", []), 10))
    return "\n".join(out)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1 or not Path(args[0]).is_dir():
        print("usage: scan_ds.py <repo-root> [--json]", file=sys.stderr)
        return 2
    result = scan(args[0])
    print(json.dumps(result, indent=2) if "--json" in argv else markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
