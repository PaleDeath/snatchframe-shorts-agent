async (page) => {
  const CHANNEL = 'YOUR_CHANNEL_ID'; // UC... from studio.youtube.com URL (set once: see docs/04-posting.md)
  // publish one draft (by video ID) once YouTube's checks say "No issues found"; poll up to ~8 min
  const ID = '__ID__';
  for (let attempt = 0; attempt < 8; attempt++) {
    page.once('dialog', d => d.accept().catch(() => {}));
    await page.goto(`https://studio.youtube.com/channel/${CHANNEL}/videos/short`, { waitUntil: 'load' });
    await page.waitForSelector('ytcp-video-row', { timeout: 45000 });
    await page.waitForTimeout(3000);
    const row = page.locator('ytcp-video-row').filter({ has: page.locator(`a[href*="${ID}"]`) }).first();
    if (!(await row.count())) return 'NOT FOUND ' + ID;
    if (!/Draft/.test(await row.innerText())) return 'ALREADY PUBLIC ' + ID;
    await row.hover();
    await row.getByRole('button', { name: 'Edit draft' }).click();
    await page.waitForTimeout(6000);
    await page.evaluate(() => document.querySelectorAll('#google-hats-survey').forEach(e => e.remove()));
    const dlg = page.locator('ytcp-uploads-dialog');
    const s = await dlg.innerText();
    const note = (s.match(/Checks complete[^\n]*/) || ['pending'])[0];
    if (/No issues found/.test(note)) {
      for (let i = 0; i < 3; i++) { await page.click('#next-button'); await page.waitForTimeout(1500); }
      await page.click('tp-yt-paper-radio-button[name=PUBLIC]');
      await page.waitForTimeout(1000);
      await page.getByRole('button', { name: 'Publish', exact: true }).click();
      await page.waitForTimeout(6000);
      await page.getByRole('button', { name: 'Close' }).last().click().catch(() => {});
      return 'PUBLISHED https://youtube.com/shorts/' + ID;
    }
    if (/Claimed|restrict|blocked/i.test(note)) { await dlg.getByRole('button', { name: 'Close' }).first().click().catch(() => {}); return 'HOLD ' + note; }
    await dlg.getByRole('button', { name: 'Close' }).first().click().catch(() => {});
    await page.waitForTimeout(60000);
  }
  return 'STILL PENDING ' + ID;
}
