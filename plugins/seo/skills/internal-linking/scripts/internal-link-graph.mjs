#!/usr/bin/env node
// Builds the site's internal link graph from source files. Reads source files only; prints JSON to stdout,
// or writes it to the --out= file (so no shell redirect is needed).
// Usage: node scripts/internal-link-graph.mjs --site=https://example.com --money=work,case-studies,contact --out=seo/internal-link-graph.json
// Before editing, use --out=seo/internal-link-graph.before.json instead, so the after run does not overwrite it.
// --money sets the target page prefixes (the default list is for a product site); --site strips the production
// origin from absolute links. Both flags also read from the MONEY and SITE env vars.
// Adapted from Illyism/seo-skills@88b0052 (MIT as declared in the repo): Astro layouts count as sitewide,
// and money-page prefixes are configurable. The toolkit copy adds --out=.
import { readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs'
import { join, sep } from 'node:path'

const flag = (name) => process.argv.slice(2).find((a) => a.startsWith(`--${name}=`))?.slice(name.length + 3)
const ROOTS = ['app', 'pages', 'content', 'src', 'components']
const EXT = /\.(mdx?|[jt]sx?|astro)$/
// Files whose links appear on every page (nav, footer, layouts). Counted as sitewide, not contextual.
const CHROME = /(^|\/)layouts\/|(layout[^/]*|(nav|header|footer|sidebar)[^/]*)\.([jt]sx?|astro)$/i
const MONEY_PREFIXES = (flag('money') ?? process.env.MONEY ?? 'pricing,use-cases,vs,alternatives,tools,features,integrations,compare')
  .split(',').map((s) => s.trim().replace(/^\/+|\/+$/g, '')).filter(Boolean)
const isMoney = (route) => MONEY_PREFIXES.some((p) => route === '/' + p || route.startsWith('/' + p + '/')) || /-alternative$/.test(route)
const SITE = (flag('site') ?? process.env.SITE ?? '').replace(/\/+$/, '')

const walk = (dir, out = []) => {
  let names
  try { names = readdirSync(dir) } catch { return out }
  for (const n of names) {
    if (n === 'node_modules' || n.startsWith('.')) continue
    const p = join(dir, n)
    if (statSync(p).isDirectory()) walk(p, out)
    else if (EXT.test(n)) out.push(p)
  }
  return out
}
const norm = (p) => (p.length > 1 ? p.replace(/\/+$/, '') : p)

function routeOf(file) {
  const f = file.split(sep).join('/')
  let m
  if ((m = f.match(/^(?:src\/)?content\/(.+)\.mdx?$/))) return norm('/' + m[1].replace(/(^|\/)index$/, ''))
  if ((m = f.match(/^(?:src\/)?app\/(?:(.*)\/)?page\.[jt]sx?$/))) {
    const r = (m[1] ?? '').replace(/\([^)]*\)\/?/g, '')
    return r.includes('[') ? null : norm('/' + r) // dynamic templates are covered by their content files
  }
  if ((m = f.match(/^(?:src\/)?pages\/(.+)\.(?:[jt]sx?|astro|mdx?)$/))) {
    if (/^(_|api\/)/.test(m[1]) || m[1].includes('[')) return null
    return norm('/' + m[1].replace(/(^|\/)index$/, ''))
  }
  return null
}

const pages = new Map(), inbound = new Map(), sitewide = new Set()
for (const file of [...new Set(ROOTS.flatMap((r) => walk(r)))]) {
  let text = readFileSync(file, 'utf8')
  if (SITE) text = text.split(SITE).join('')
  const links = new Set()
  for (const re of [/\]\((\/[^)\s"'#?]*)/g, /href=\{?\s*["'`](\/[^"'`#?\s]*)/g])
    for (const m of text.matchAll(re)) if (!m[1].includes('${')) links.add(norm(m[1])) // skip `/blog/${slug}` template literals
  if (CHROME.test(file.split(sep).join('/'))) { links.forEach((l) => sitewide.add(l)); continue }
  const route = routeOf(file)
  if (!route) continue
  pages.set(route, file)
  for (const l of links) if (l !== route) (inbound.get(l) ?? inbound.set(l, new Set()).get(l)).add(route)
}

const rows = [...pages].map(([route, file]) => ({
  route, file,
  contextualInbound: inbound.get(route)?.size ?? 0,
  linkedFrom: [...(inbound.get(route) ?? [])],
  inNavOrFooter: sitewide.has(route),
  money: isMoney(route),
})).sort((a, b) => a.contextualInbound - b.contextualInbound)

const json = JSON.stringify({
  generatedAt: new Date().toISOString(),
  moneyPrefixes: MONEY_PREFIXES,
  orphanMoneyPages: rows.filter((r) => r.money && r.contextualInbound < 3).map((r) => r.route),
  pages: rows,
}, null, 2)
const OUT = flag('out')
if (OUT) writeFileSync(OUT, json + '\n')
else console.log(json)
