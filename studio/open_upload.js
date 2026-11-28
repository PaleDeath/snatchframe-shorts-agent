async (page) => {
  const CHANNEL = 'YOUR_CHANNEL_ID'; // UC... from studio.youtube.com URL (set once: see docs/04-posting.md)
  // open YouTube Studio's upload dialog via Create > Upload videos (role selectors; Studio IDs change).
  // Always start from a fresh content page: leftover "video published" overlays block the Create button.
  page.once('dialog', d => d.accept().catch(() => {}));
  await page.goto(`https://studio.youtube.com/channel/${CHANNEL}/videos/short`, { waitUntil: 'load' });
  await page.waitForTimeout(2500);
  await page.keyboard.press('Escape').catch(() => {});
  await page.getByRole('button', { name: 'Create', exact: true }).click({ timeout: 30000 });
  await page.getByRole('menuitem', { name: 'Upload videos' }).click({ timeout: 15000 });
  await page.waitForSelector('#select-files-button', { timeout: 30000 });
  return 'ready';
}
