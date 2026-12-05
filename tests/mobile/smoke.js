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
const srv = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]); if (p === '/') p = '/index.html';
  const f = p === '/index.html' ? page : path.join(root, p);
  if (!fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': p.endsWith('.json') ? 'application/json' : 'text/html; charset=utf-8' });
  res.end(fs.readFileSync(f));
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
  await b.close(); srv.close();
  process.exitCode = errs.length ? 1 : 0;
});
