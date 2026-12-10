#!/usr/bin/env python3
"""Turn an assessment report (Markdown) into one self-contained HTML page (standard library only).

Usage:
  python3 -I report_html.py <report.md> <report.html>

Handles the Markdown the report template uses: headings, paragraphs, bullet and
numbered lists, tables, bold, italics, inline code, links and HTML comments
(dropped). No external assets; light and dark themes follow the reader's system.
"""

import html
import re
import sys

CSS = """
:root{--bg:#fbfaf7;--ink:#1d1d1b;--muted:#6b6a66;--line:#dedad2;--head:#f1efe9;--link:#1f5fa8}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--ink:#ecebe7;--muted:#a3a19b;--line:#3a3936;--head:#22211f;--link:#8bb8ef}}
*{box-sizing:border-box}body{margin:0;padding:32px 16px 64px;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,sans-serif}
main{max-width:900px;margin:0 auto}h1{font-size:1.8rem;line-height:1.2;margin:0 0 12px}h2{font-size:1.3rem;margin:40px 0 12px;padding-top:12px;border-top:1px solid var(--line)}
h3{font-size:1.05rem;margin:28px 0 8px}p,li{max-width:72ch}a{color:var(--link)}code{font-size:.9em;background:var(--head);padding:1px 4px;border-radius:4px}
.table{overflow-x:auto;margin:12px 0}table{border-collapse:collapse;width:100%;font-size:.92rem}th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:var(--head)}ul,ol{padding-left:1.3em}
"""


def inline(text):
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", out)
    out = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|[^)\s:]+)\)", r'<a href="\2">\1</a>', out)
    out = re.sub(r'(?<!["=>])(https?://[^\s<),]+[^\s<),.;:])', r'<a href="\1">\1</a>', out)
    return out


def cells(row):
    return [c.strip() for c in row.strip().strip("|").split("|")]


def convert(md):
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lines = md.splitlines()
    out, i, title = [], 0, "Assessment"
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            level = len(m.group(1))
            if level == 1:
                title = m.group(2)
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            i += 1
            continue
        if line.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1]):
            head = cells(line)
            i += 2
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            t = ["<div class=\"table\"><table><thead><tr>"] + [f"<th>{inline(c)}</th>" for c in head] + ["</tr></thead><tbody>"]
            for r in rows:
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", line):
            ordered = bool(re.match(r"^\s*\d+\.", line))
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines) and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                item = re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i])
                i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                    item += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{inline(item)}</li>")
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,4}\s|\s*\||\s*([-*]|\d+\.)\s)", lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append("<p>" + "<br>".join(inline(p) for p in para) + "</p>")
    return title, "\n".join(out)


def main():
    if len(sys.argv) != 3:
        print("usage: python3 -I report_html.py <report.md> <report.html>")
        return 2
    with open(sys.argv[1], encoding="utf-8") as fh:
        title, body = convert(fh.read())
    page = (f"<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            f"<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            f"<meta name=\"robots\" content=\"noindex\">\n<title>{html.escape(title)}</title>\n"
            f"<style>{CSS}</style>\n</head>\n<body>\n<main>\n{body}\n</main>\n</body>\n</html>\n")
    with open(sys.argv[2], "w", encoding="utf-8") as fh:
        fh.write(page)
    print(f"wrote {sys.argv[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
