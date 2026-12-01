#!/usr/bin/env node
// For each post, prints where the first link to a money page sits in the body (percent of characters after
// frontmatter) and PASS if it is in the upper 40%, FAIL otherwise, NONE if there is no money link.
// Read-only. Usage: node scripts/money-link-position.mjs --money=work,case-studies,contact src/content/blog/*.md*
// Replaces the inline `node -e` one-liner in the upstream skill (Illyism/seo-skills@88b0052, MIT as declared).
import { readFileSync } from 'node:fs'

const args = process.argv.slice(2)
const moneyArg = args.find((a) => a.startsWith('--money='))?.slice('--money='.length)
const files = args.filter((a) => !a.startsWith('--'))
const prefixes = (moneyArg ?? process.env.MONEY ?? 'pricing,use-cases,vs,alternatives,tools,features,integrations,compare')
  .split(',').map((s) => s.trim().replace(/^\/+|\/+$/g, '')).filter(Boolean)
const escape = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
const link = new RegExp('(\\]\\(|href=["\'{`]+)/(' + prefixes.map(escape).join('|') + ')(?=[/"\'`)?#]|$)')

let failed = 0
for (const file of files) {
  const body = readFileSync(file, 'utf8').replace(/^---\n[\s\S]*?\n---\n/, '')
  const i = body.search(link)
  const ok = i >= 0 && i / body.length <= 0.4
  if (!ok) failed++
  console.log(i < 0 ? 'NONE' : Math.round((i / body.length) * 100) + '%', ok ? 'PASS' : 'FAIL', file)
}
process.exit(failed ? 1 : 0)
