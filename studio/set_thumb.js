async (page) => {
  // Step 1 of 3 for a custom Short thumbnail: open the edit page and click Thumbnail > Upload file.
  // Step 2: browser_file_upload with the JPG (the MCP intercepts the chooser). Step 3: save_thumb.js (NOT auto-saved; navigating away discards it).
  const ID = '__ID__';
  page.once('dialog', d => d.accept().catch(() => {})); await page.goto('about:blank'); await page.goto(`https://studio.youtube.com/video/${ID}/edit`, { waitUntil: 'load' }); await page.reload({ waitUntil: 'load' });
  await page.waitForSelector('#title-textarea #textbox', { timeout: 60000 });
  await page.waitForTimeout(2500);
  await page.evaluate(() => document.querySelectorAll('#google-hats-survey').forEach(e => e.remove()));
  await page.getByRole('button', { name: /Upload file/i }).first().click();
}
