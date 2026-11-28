async (page) => {
  // Move an already-scheduled video to DATE TIME (IST): edit page > Visibility > Schedule > Done > Save.
  const ID = '__ID__', DATE = '__DATE__', TIME = '__TIME__';
  page.once('dialog', d => d.accept().catch(() => {}));
  // Studio is an SPA: goto from another edit page can keep the OLD video's editor. Blank + reload, then verify the ID.
  await page.goto('about:blank');
  await page.goto(`https://studio.youtube.com/video/${ID}/edit`, { waitUntil: 'load' });
  await page.reload({ waitUntil: 'load' });
  await page.waitForSelector('#title-textarea #textbox', { timeout: 60000 });
  await page.waitForTimeout(2500);
  if (!(await page.locator('body').innerText()).includes(`youtube.com/shorts/${ID}`)) return 'WRONG VIDEO LOADED, nothing changed';
  await page.evaluate(() => document.querySelectorAll('#google-hats-survey').forEach(e => e.remove()));
  await page.getByText('Scheduled', { exact: true }).first().click();
  await page.waitForTimeout(1500);
  await page.click('ytcp-visibility-scheduler #datepicker-trigger');
  const dateIn = page.locator('ytcp-date-picker tp-yt-paper-input input').first();
  await dateIn.fill(DATE); await dateIn.press('Enter');
  await page.waitForTimeout(800);
  const timeIn = page.locator('ytcp-visibility-scheduler #time-of-day-container input');
  await timeIn.click(); await timeIn.fill(TIME); await timeIn.press('Enter');
  await page.waitForTimeout(800);
  await page.locator('#save-button, ytcp-button#save-button').first().click();  // "Done" in the visibility dialog
  await page.waitForTimeout(1500);
  await page.locator('#save').click();
  for (let i = 0; i < 15; i++) {
    await page.waitForTimeout(1000);
    if ((await page.locator('#save').getAttribute('aria-disabled')) === 'true') break;
  }
  await page.getByText('Scheduled', { exact: true }).first().click();
  await page.waitForTimeout(1500);
  const now = await page.locator('ytcp-visibility-scheduler input').evaluateAll(es => es.map(e => e.value).join(' '));
  const d = await page.locator('ytcp-visibility-scheduler #datepicker-trigger').innerText();
  await page.keyboard.press('Escape');
  return `NOW ${d.trim()} ${now}`;
}
