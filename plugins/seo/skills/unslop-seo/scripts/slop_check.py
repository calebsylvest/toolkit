#!/usr/bin/env python3
"""Flag lines that hit the unslop-seo slop table (rows 1-8, 10, 14, 17, 18 and part of 19).

Read-only. Skips fenced code blocks. Prints each offending line and exits 1 if any remain.

Usage:
  python3 scripts/slop_check.py <file> [<file> ...]
  python3 scripts/slop_check.py --allow=curly-quotes,em-dash <file> [<file> ...]
  python3 scripts/slop_check.py --list-rules

--allow names rules the project's house style permits (for example a style guide that keeps
curly quotes or allows the occasional em dash). An allowed rule never fails the check; lines
that hit only allowed rules are listed as "allowed" and don't count as hits.

Extracted from the inline heredoc in Illyism/seo-skills@88b0052 (content/unslop-seo, MIT as declared
in the repo) so it runs as a plain script. With no --allow the combined pattern is the upstream one,
split into named rules.
"""
import argparse
import re
import sys

# (slug, where in the skill, pattern). Together these match exactly what the upstream single pattern did.
RULES = [
    ("em-dash", "row 1", r"—"),
    ("en-dash", "row 1", r"–"),
    ("spaced-hyphen", "row 1", r"(?<=[A-Za-z0-9,)]) - (?=[A-Za-z0-9(])"),
    ("contrast-frame", "row 2", r"\bnot (just|only) [^.]{1,60}?(\bbut\b|[,;] it'?s\b)|\bit'?s not [^.,]{1,40}, it'?s\b"),
    ("ai-vocabulary", "row 3", r"\b(delve\w*|pivotal|tapestry|landscape|testament|underscor\w*|foster\w*|garner\w*"
                               r"|interplay|intricate|crucial|vibrant|showcas\w*|moreover|furthermore|additionally)\b"),
    ("metaphor-nouns", "row 4", r"\b(paradigm|bedrock|substrate|north star|flywheel|nexus|locus)\b"),
    ("fancy-is", "row 5", r"\b(serves as|stands as|boasts)\b"),
    ("puffery", "row 6", r"\b(seamless\w*|blazing-fast|groundbreaking|game-changing|cutting-edge|revolutionary"
                         r"|world-class|next-generation|robust)\b"),
    ("pompous-verbs", "row 8", r"\b(utiliz\w*|leverag\w*|in order to|due to the fact that|facilitat\w*|commenc\w*)\b"),
    ("adverbs", "row 10", r"\b(significantly|easily)\b"),
    ("vague-attribution", "phase 1 (sources)", r"\b(experts (believe|say|agree)|industry reports|studies show|many teams find)\b"),
    ("false-ranges", "row 14", r"\b(from startups to)\b"),
    ("curly-quotes", "row 17", r"[“”‘’]"),
    ("chatbot-artifacts", "row 18", r"\b(in this (article|guide|post)|let'?s dive|i hope this helps|as we have seen)\b"),
    ("formulaic-transitions", "row 19", r"\b(in conclusion|in today'?s fast-paced)\b"),
]
COMPILED = [(slug, row, re.compile(pat, re.I)) for slug, row, pat in RULES]
SLUGS = [slug for slug, _, _ in RULES]


def parse_args(argv):
    rule_lines = "\n".join(f"  {slug:<22} {row}" for slug, row, _ in RULES)
    parser = argparse.ArgumentParser(
        prog="slop_check.py",
        description="Flag lines that hit the unslop-seo slop table. Skips fenced code blocks. "
        "Exits 1 if any line hits a rule that isn't allowed, 0 otherwise.",
        epilog="rules (slug, where in the skill):\n" + rule_lines + "\n\n"
        "example: python3 scripts/slop_check.py --allow=curly-quotes,em-dash src/content/blog/post.mdx",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("paths", nargs="*", metavar="file", help="Markdown, MDX, Astro, TSX or HTML files to check")
    parser.add_argument(
        "--allow",
        action="append",
        default=[],
        metavar="RULE[,RULE]",
        help="rules the house style permits, comma-separated or repeated (e.g. --allow=curly-quotes,em-dash). "
        "Allowed hits are listed but don't fail the check.",
    )
    parser.add_argument("--list-rules", action="store_true", help="print the rule slugs and exit")
    args = parser.parse_args(argv)
    allowed = {name.strip() for value in args.allow for name in value.split(",") if name.strip()}
    unknown = sorted(allowed - set(SLUGS))
    if unknown:
        parser.error(f"unknown rule(s) in --allow: {', '.join(unknown)}. Known rules: {', '.join(SLUGS)}")
    return args, allowed


def main(argv):
    args, allowed = parse_args(argv)
    if args.list_rules:
        for slug, row, _ in RULES:
            print(f"{slug}\t{row}")
        return 0
    hits = 0
    allowed_lines = 0
    for path in args.paths:
        fence = False
        with open(path, encoding="utf-8") as fh:
            for i, line in enumerate(fh, 1):
                if line.lstrip().startswith(("```", "~~~")):
                    fence = not fence
                    continue
                if fence:
                    continue
                matched = [slug for slug, _, pat in COMPILED if pat.search(line)]
                if not matched:
                    continue
                if any(slug not in allowed for slug in matched):
                    hits += 1
                    print(f"{path}:{i}: {line.strip()[:160]}")
                else:
                    allowed_lines += 1
                    print(f"{path}:{i}: [allowed: {', '.join(matched)}] {line.strip()[:160]}")
    print(f"{hits} hits")
    if allowed:
        print(f"{allowed_lines} allowed (--allow={','.join(sorted(allowed))})")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
