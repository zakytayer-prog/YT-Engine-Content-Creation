const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2600, height: 1500 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(__dirname, 'sheet.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  const out = path.resolve(__dirname, '..', 'assets');
  const map = { banner: 'channel/my-take-banner-2560x1440.png', thumbA: 'templates/thumbnail-yellow-1280x720.png',
    thumbB: 'templates/thumbnail-ink-1280x720.png', cap: 'templates/shorts-caption-1080x1920.png', end: 'templates/end-card-1920x1080.png' };
  const fs = require('fs');
  for (const [id, f] of Object.entries(map)) {
    fs.mkdirSync(path.dirname(path.join(out, f)), { recursive: true });
    await p.locator('#' + id).screenshot({ path: path.join(out, f) });
  }
  // avatar 800 from the SVG mark
  const a = await b.newPage({ viewport: { width: 800, height: 800 } });
  await a.goto('file://' + path.join(out, 'logos', 'my-take-avatar.svg'));
  await a.setContent(`<body style="margin:0"><img src="file://${path.join(out,'logos','my-take-avatar.svg')}" width="800" height="800"></body>`);
  await a.waitForTimeout(200);
  await a.screenshot({ path: path.join(out, 'channel', 'my-take-avatar-800.png') });
  await b.close();
})();
