async (page) => {
  const CHANNEL = 'YOUR_CHANNEL_ID'; // UC... from studio.youtube.com URL (set once: see docs/04-posting.md)
  // publish every Draft row whose checks passed with "No issues found"; report the rest
  page.once('dialog', d => d.accept().catch(() => {}));
  await page.goto(`https://studio.youtube.com/channel/${CHANNEL}/videos/short`, { waitUntil: 'load' });
  await page.waitForSelector('ytcp-video-row', { timeout: 45000 });
  await page.waitForTimeout(3000);
  const out = [];
  for (let round = 0; round < 6; round++) {
    const btn = page.getByRole('button', { name: 'Edit draft' }).nth(round - out.filter(o => o.startsWith('PUBLISHED')).length);
    if (!(await btn.count())) break;
    await btn.click();
    await page.waitForSelector('ytcp-uploads-dialog', { timeout: 30000 });
    await page.waitForTimeout(2500);
    const dlg = page.locator('ytcp-uploads-dialog');
    const title = (await dlg.locator('#dialog-title, h1').first().innerText().catch(() => '')).slice(0, 50);
    await dlg.getByText('Visibility', { exact: true }).first().click().catch(() => {});
    await page.waitForTimeout(2000);
    await page.click('tp-yt-paper-radio-button[name=PUBLIC]').catch(() => {});
    await page.waitForTimeout(1000);
    const s = await dlg.innerText();
    const note = (s.match(/Checks complete[^\n]*|processing[^\n]*|Checking[^\n]*/i) || ['?'])[0];
    if (/No issues found/i.test(note)) {
      await page.getByRole('button', { name: 'Publish', exact: true }).click();
      await page.waitForTimeout(6000);
      const b = await page.locator('body').innerText();
      out.push('PUBLISHED ' + title + ' ' + ((b.match(/https:\/\/youtube\.com\/shorts\/[\w-]+/) || [''])[0]));
      await page.getByRole('button', { name: 'Close' }).last().click().catch(() => {});
    } else {
      out.push('WAIT ' + title + ' | ' + note);
      await dlg.locator('#close-button').first().click().catch(() => {});
      await page.keyboard.press('Escape').catch(() => {});
    }
    await page.waitForTimeout(2500);
  }
  return out.join('\n') || 'no drafts';
}
