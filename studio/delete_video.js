async (page) => {
  const CHANNEL = 'YOUR_CHANNEL_ID'; // UC... from studio.youtube.com URL (set once: see docs/04-posting.md)
  // permanently delete the Shorts whose IDs are listed . IRREVERSIBLE: only with the owner's OK for these exact IDs
  const IDS = __IDS__;
  const out = [];
  for (const id of IDS) {
    page.once('dialog', d => d.accept().catch(() => {}));
    await page.goto(`https://studio.youtube.com/channel/${CHANNEL}/videos/short`, { waitUntil: 'load' });
    await page.waitForSelector('ytcp-video-row', { timeout: 45000 });
    await page.waitForTimeout(3000);
    const row = page.locator('ytcp-video-row').filter({ has: page.locator(`a[href*="${id}"]`) }).first();
    if (!(await row.count())) { out.push('NOT FOUND ' + id); continue; }
    const title = (await row.locator('#video-title').innerText()).slice(0, 50);
    await row.hover();
    await row.locator('[aria-label="Options"], #menu-button, ytcp-icon-button[aria-label*="ption"]').first().click();
    await page.waitForTimeout(1200);
    await page.getByRole('menuitem', { name: /Delete forever/i }).click();
    await page.waitForTimeout(1500);
    const dlg = page.locator('ytcp-confirmation-dialog, tp-yt-paper-dialog').filter({ hasText: /delete/i }).last();
    await dlg.locator('#checkbox-container').first().click();
    await page.waitForTimeout(800);
    await dlg.getByRole('button', { name: /Delete forever/i }).click();
    await page.waitForTimeout(4000);
    out.push('DELETED ' + id + ' ' + title);
  }
  return out.join('\n');
}
