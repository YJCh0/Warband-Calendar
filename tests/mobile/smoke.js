const { chromium, devices } = require('playwright');
const http = require('http'); const fs = require('fs'); const path = require('path');
// Phone page smoke test: serves 2_PC_Program/mobile/index.html with fixture data, opens it as an iPhone,
// toggles the display settings, taps a day and saves screenshots to tests/out/. Fails on page errors.
//   npm i playwright && npx playwright install chromium   (once)
//   node tests/mobile/smoke.js
const root = path.join(__dirname, 'fixture');
const page = path.join(__dirname, '..', '..', '2_PC_Program', 'mobile', 'index.html');
const outDir = path.join(__dirname, '..', 'out');
fs.mkdirSync(outDir, { recursive: true });
let injectTz = null;   // second pass: pretend the realm is 17 hours behind this machine
const srv = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]); if (p === '/') p = '/index.html';
  const f = p === '/index.html' ? page : path.join(root, p);
  if (!fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': p.endsWith('.json') ? 'application/json' : 'text/html; charset=utf-8' });
  let body = fs.readFileSync(f);
  if (injectTz != null && p.endsWith('calendar.json')) { const j = JSON.parse(body); j.realmUtc = injectTz; body = JSON.stringify(j); }
  res.end(body);
}).listen(0, async () => {
  const port = srv.address().port;
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  const pg = await ctx.newPage();
  const errs = []; pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.goto(`http://127.0.0.1:${port}/`); await pg.waitForTimeout(700);
  await pg.click('#dispBtn'); await pg.waitForTimeout(200);
  await pg.screenshot({ path: path.join(outDir, 'mobile_settings.png') });
  for (const k of ['weekly', 'raid']) { await pg.click(`[data-disp="${k}"]`); await pg.waitForTimeout(50); }
  await pg.click('#close'); await pg.waitForTimeout(100);
  await pg.click('.cell[data-date="2026-12-10"]'); await pg.waitForTimeout(200);
  await pg.screenshot({ path: path.join(outDir, 'mobile_calendar.png'), fullPage: true });
  console.log('stored:', await pg.evaluate(() => localStorage.getItem('wc_disp')), '| errors:', errs.length ? errs : 'none');
  // busy day: one-line events; simple ribbons: thin lines only
  const busy = await pg.evaluate(() => { const c = document.querySelector('.cell[data-date="2026-12-10"]'); return { ev: c.querySelectorAll('.ev').length, compact: c.querySelectorAll('.ev.c').length, more: (c.querySelector('.more') || {}).textContent || '', named: [...c.querySelectorAll('.rb:not(.thin)')].length }; });
  await pg.evaluate(() => { setDisp('ribbonSimple', true); render(); });
  const simple = await pg.evaluate(() => { const c = document.querySelector('.cell[data-date="2026-12-10"]'); return [...c.querySelectorAll('.rb:not(.thin)')].length; });
  await pg.screenshot({ path: path.join(outDir, 'mobile_busy_simple.png') });
  await pg.evaluate(() => { setDisp('ribbonSimple', false); render(); });
  console.log('busy day:', busy, '| named ribbons in simple view:', simple);
  if (!busy.compact || simple !== 0) errs.push('busy day / simple ribbons check failed');
  // time zones: realm 17h behind → the detail sheet shows "my time" too; with the setting on, times move
  injectTz = (-new Date().getTimezoneOffset() * 60) - 17 * 3600;
  await pg.reload(); await pg.waitForTimeout(700);
  const key = fs.readFileSync(path.join(root, 'key.txt'), 'utf8').trim();
  const before = await pg.evaluate((k) => { openDetail(k); const e = allEvents().find((x) => x.key === k); return [e.date, e.hour, otherTime(e)]; }, key);
  await pg.evaluate(() => { setDisp('localTime', true); render(); });
  const after = await pg.evaluate((k) => { const e = allEvents().find((x) => x.key === k); return [e.date, e.hour, otherTime(e)]; }, key);
  console.log('tz realm view:', before, '| my time view:', after);
  if (!before[2] || !after[2] || (before[0] === after[0] && before[1] === after[1])) errs.push('time zone check failed');
  await b.close(); srv.close();
  process.exitCode = errs.length ? 1 : 0;
});
