async (page) => {
  const CHANNEL = 'YOUR_CHANNEL_ID'; // UC... from studio.youtube.com URL (set once: see docs/04-posting.md)
  // Review loop step 1: every Short on the first page of the Shorts tab with its date, views, comments and likes.
  await page.goto('about:blank');
  await page.goto(`https://studio.youtube.com/channel/${CHANNEL}/videos/short`, { waitUntil: 'load' });
  await page.waitForSelector('ytcp-video-row', { timeout: 45000 });
  await page.waitForTimeout(4000);
  const rows = page.locator('ytcp-video-row'), out = [];
  for (let i = 0; i < await rows.count(); i++) {
    const r = rows.nth(i);
    const title = (await r.locator('#video-title').innerText()).slice(0, 70);
    const cells = await r.locator('[class*="date"], [class*="views"], [class*="comments"], [class*="likes"]').allInnerTexts();
    out.push(`${title} || ${cells.map(c => c.replace(/\s+/g, ' ').trim()).join(' / ')}`);
  }
  return out.join('\n');
}
