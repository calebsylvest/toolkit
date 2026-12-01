#!/usr/bin/env python3
"""Flag lines that hit the unslop-seo slop table (rows 1-8, 10, 14, 17, 18 and part of 19).

Read-only. Skips fenced code blocks. Prints each offending line and exits 1 if any remain.
Usage: python3 scripts/slop_check.py <file> [<file> ...]

Extracted from the inline heredoc in Illyism/seo-skills@88b0052 (content/unslop-seo, MIT as declared
in the repo) so it runs as a plain script. Pattern unchanged.
"""
import re
import sys

PAT = re.compile(
    r"[–—“”‘’]"
    r"|(?<=[A-Za-z0-9,)]) - (?=[A-Za-z0-9(])"
    r"|\bnot (just|only) [^.]{1,60}?(\bbut\b|[,;] it'?s\b)|\bit'?s not [^.,]{1,40}, it'?s\b"
    r"|\b(delve\w*|pivotal|tapestry|landscape|testament|underscor\w*|foster\w*|garner\w*"
    r"|interplay|intricate|crucial|vibrant|showcas\w*|utiliz\w*|leverag\w*|seamless\w*"
    r"|paradigm|bedrock|substrate|north star|flywheel|nexus|locus"
    r"|blazing-fast|groundbreaking|game-changing|cutting-edge|revolutionary|world-class|next-generation|robust"
    r"|serves as|stands as|boasts|in order to|due to the fact that|facilitat\w*|commenc\w*"
    r"|significantly|easily|experts (believe|say|agree)|industry reports|studies show|many teams find"
    r"|from startups to|in this (article|guide|post)|let'?s dive|i hope this helps|as we have seen|in conclusion"
    r"|in today'?s fast-paced|moreover|furthermore|additionally)\b",
    re.I,
)


def main(paths):
    hits = 0
    for path in paths:
        fence = False
        with open(path, encoding="utf-8") as fh:
            for i, line in enumerate(fh, 1):
                if line.lstrip().startswith(("```", "~~~")):
                    fence = not fence
                    continue
                if not fence and PAT.search(line):
                    hits += 1
                    print(f"{path}:{i}: {line.strip()[:160]}")
    print(f"{hits} hits")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
