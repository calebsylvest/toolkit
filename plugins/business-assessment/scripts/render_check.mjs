#!/usr/bin/env node
// Read-only rendered check of public pages in a real browser (Playwright).
//
// Usage (run from a folder where `playwright` is installed, e.g. a dev dependency):
//   node render_check.mjs <url> [<url> ...] [--out <folder>] [--throttle]
//
// --throttle slows the mobile run to roughly Lighthouse's mobile profile (slow 4G, 4x CPU),
// the fallback when PageSpeed Insights is unavailable.
//
// For each URL, on a mobile viewport (390x844, touch) and a desktop one (1366x900):
//   - load time, LCP, CLS, request count and transferred bytes (from the browser's own timing APIs)
//   - rendered h1 count, horizontal overflow, small tap targets (mobile)
//   - forms and their visible fields AFTER scripts run (builders often render forms client-side)
//   - images without alt, buttons and links without an accessible name
//   - a full-page screenshot per viewport in --out (default: ./render-check)
// It never types into, clicks or submits anything, and blocks no requests. It does not log in.
// Lab numbers from one load on one machine: treat them as a rough signal, not a verdict.

import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const require = createRequire(join(process.cwd(), 'noop.js'));
const { chromium, devices } = require('playwright');

const args = process.argv.slice(2);
let out = 'render-check';
let throttle = false;
const urls = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--out') out = args[++i];
  else if (args[i] === '--throttle') throttle = true;
  else urls.push(args[i]);
}
if (!urls.length) {
  console.error('usage: node render_check.mjs <url> [<url> ...] [--out <folder>]');
  process.exit(2);
}
mkdirSync(out, { recursive: true });

const VIEWPORTS = {
  mobile: { ...devices['iPhone 13'] },
  desktop: { viewport: { width: 1366, height: 900 } },
};

function slug(u) {
  const p = new URL(u).pathname.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '');
  return p || 'home';
}

const browser = await chromium.launch();
const results = [];
for (const url of urls) {
  for (const [name, opts] of Object.entries(VIEWPORTS)) {
    const context = await browser.newContext({ ...opts });
    await context.addInitScript(() => {
      window.__lcp = 0; window.__cls = 0;
      new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lcp = e.startTime; })
        .observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; })
        .observe({ type: 'layout-shift', buffered: true });
    });
    const page = await context.newPage();
    if (throttle && name === 'mobile') {
      // Roughly Lighthouse's mobile profile: slow 4G (150 ms RTT, ~1.6 Mbps down) and a 4x slower CPU.
      const cdp = await context.newCDPSession(page);
      await cdp.send('Network.enable');
      await cdp.send('Network.emulateNetworkConditions', {
        offline: false, latency: 150, downloadThroughput: (1.6 * 1024 * 1024) / 8, uploadThroughput: (750 * 1024) / 8,
      });
      await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    }
    let requests = 0;
    page.on('request', () => { requests++; });
    const t0 = Date.now();
    let status = 0;
    try {
      const resp = await page.goto(url, { waitUntil: 'load', timeout: 60000 });
      status = resp ? resp.status() : 0;
      await page.waitForTimeout(3000);
    } catch (e) {
      results.push({ url, viewport: name, error: String(e) });
      await context.close();
      continue;
    }
    const loadMs = Date.now() - t0;
    const data = await page.evaluate(() => {
      const nav = performance.getEntriesByType('navigation')[0] || {};
      const res = performance.getEntriesByType('resource');
      const bytes = res.reduce((s, r) => s + (r.transferSize || 0), 0) + (nav.transferSize || 0);
      const visible = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
      const name = (el) => (el.getAttribute('aria-label') || el.getAttribute('title') || el.innerText || el.querySelector('img[alt]')?.alt || '').trim();
      const forms = [...document.querySelectorAll('form')].filter(visible).map((f) => ({
        fields: [...f.querySelectorAll('input, select, textarea')].filter((x) => x.type !== 'hidden' && visible(x))
          .map((x) => x.getAttribute('aria-label') || x.name || x.placeholder || x.id || x.type),
      }));
      const small = [...document.querySelectorAll('a, button, [role=button]')].filter(visible)
        .filter((el) => { const r = el.getBoundingClientRect(); return r.width < 24 || r.height < 24; }).length;
      return {
        domContentLoadedMs: Math.round(nav.domContentLoadedEventEnd || 0),
        loadEventMs: Math.round(nav.loadEventEnd || 0),
        lcpMs: Math.round(window.__lcp), cls: Math.round(window.__cls * 1000) / 1000,
        transferKB: Math.round(bytes / 1024), resources: res.length,
        h1: [...document.querySelectorAll('h1')].filter(visible).map((h) => h.innerText.trim().slice(0, 120)),
        overflowX: document.documentElement.scrollWidth > window.innerWidth + 1,
        imagesNoAlt: [...document.images].filter(visible).filter((i) => !(i.getAttribute('alt') || '').trim()).length,
        unnamedControls: [...document.querySelectorAll('a, button')].filter(visible).filter((el) => !name(el)).length,
        smallTapTargets: small, forms,
        telLinks: [...document.querySelectorAll('a[href^="tel:"]')].filter(visible).map((a) => a.getAttribute('href')),
      };
    });
    const shot = join(out, `${slug(url)}-${name}.png`);
    await page.screenshot({ path: shot, fullPage: true });
    results.push({ url, viewport: name, status, wallLoadMs: loadMs, requests, screenshot: shot, ...data });
    await context.close();
  }
}
await browser.close();
writeFileSync(join(out, 'render-check.json'), JSON.stringify(results, null, 2));

console.log('| Page | View | Status | Load ms | LCP ms | CLS | KB | Req | H1 | Overflow | Small taps | No alt | Unnamed | Forms (fields) |');
console.log('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|');
for (const r of results) {
  if (r.error) { console.log(`| ${r.url} | ${r.viewport} | error: ${r.error.slice(0, 80)} |`); continue; }
  const forms = r.forms.map((f) => f.fields.length).join('+') || '0';
  console.log(`| ${new URL(r.url).pathname} | ${r.viewport} | ${r.status} | ${r.loadEventMs} | ${r.lcpMs} | ${r.cls} | ${r.transferKB} | ${r.requests} | ${r.h1.length} | ${r.overflowX ? 'yes' : 'no'} | ${r.smallTapTargets} | ${r.imagesNoAlt} | ${r.unnamedControls} | ${forms} |`);
}
console.log(`\nScreenshots and JSON in ${out}/`);
