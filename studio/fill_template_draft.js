async (page) => {
  const TITLE = __TITLE__, DESC = __DESC__;
  await page.waitForSelector('#title-textarea #textbox', { timeout: 60000 });
  await page.waitForTimeout(3000);
  if (await page.locator('text=Daily upload limit').count()) return 'LIMIT';
  const t = page.locator('#title-textarea #textbox');
  await t.click(); await page.keyboard.press('Control+A'); await page.keyboard.press('Delete');
  await page.keyboard.insertText(TITLE);
  const d = page.locator('#description-textarea #textbox');
  await d.click(); await page.keyboard.insertText(DESC);
  await page.evaluate(() => document.querySelectorAll('#google-hats-survey').forEach(e => e.remove()));
  await page.click('tp-yt-paper-radio-button[name=VIDEO_MADE_FOR_KIDS_NOT_MFK]');
  for (let i = 0; i < 3; i++) { await page.click('#next-button'); await page.waitForTimeout(1500); }
  await page.click('tp-yt-paper-radio-button[name=PUBLIC]');
  let status = '';
  for (let i = 0; i < 12; i++) {
    await page.waitForTimeout(10000);
    const g = page.getByRole('button', {name: 'Got it'}); if (await g.count()) await g.click().catch(()=>{});
    status = await page.locator('ytcp-uploads-dialog .footer, ytcp-uploads-dialog').first().innerText().catch(()=> '');
    if (/Checks complete/i.test(status)) break;
  }
  const note = (status.match(/Checks complete[^\n]*/i) || ['checks not complete'])[0];
  const link=(await page.locator('ytcp-uploads-dialog').innerText().catch(()=>'')).match(/https:\/\/youtube\.com\/shorts\/[\w-]+/); if (/checks not complete/.test(note)) { await page.locator('ytcp-uploads-dialog').getByRole('button', {name: 'Close'}).first().click().catch(()=>{}); await page.waitForTimeout(2500); return 'DRAFT ' + (link?link[0]:''); }
  if (!/No issues found/i.test(note)) return 'HOLD ' + note + ' ' + (link?link[0]:'');
  await page.getByRole('button', {name: 'Publish', exact: true}).click();
  await page.waitForTimeout(5000);
  const body = await page.locator('body').innerText();
  return 'PUBLISHED ' + note + ' ' + ((body.match(/https:\/\/youtube\.com\/shorts\/[\w-]+/) || [''])[0]);
}
