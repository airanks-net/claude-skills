// render_scene.js <url> <outDir> <durationMs>
// Records a full-Chromium 1920x1080 video of the page for durationMs, saves .webm in outDir.
const { chromium } = require('playwright');
(async () => {
  const url = process.argv[2], outDir = process.argv[3], durMs = parseInt(process.argv[4], 10);
  const browser = await chromium.launch({ args: ['--force-color-profile=srgb', '--disable-gpu'] });
  const context = await browser.newContext({
    viewport: { width: 1920, height: 1080 },
    deviceScaleFactor: 1,
    recordVideo: { dir: outDir, size: { width: 1920, height: 1080 } },
  });
  const page = await context.newPage();
  await page.goto(url, { waitUntil: 'load' });
  await page.waitForTimeout(durMs + 250); // small tail so the last frame is captured
  const video = page.video();
  await context.close();
  await browser.close();
  const p = await video.path();
  process.stdout.write(p + '\n');
})().catch(e => { console.error(e); process.exit(1); });
