async (page) => {
  // On the upload dialog's Visibility step: schedule as public at DATE TIME (channel time zone, IST).
  // DATE like "20 Nov 2026", TIME like "01:30" (from pipeline/next_slot.py). Only schedules once checks say "No issues found".
  const DATE = '__DATE__', TIME = '__TIME__';
  const dlg = page.locator('ytcp-uploads-dialog');
  if (!(await page.locator('ytcp-visibility-scheduler #time-of-day-container').isVisible().catch(() => false)))
    await page.click('#second-container-expand-button');
  await page.waitForTimeout(1000);
  await page.click('ytcp-visibility-scheduler #datepicker-trigger');
  const dateIn = page.locator('ytcp-date-picker tp-yt-paper-input input').first();
  await dateIn.fill(DATE); await dateIn.press('Enter');
  await page.waitForTimeout(800);
  const timeIn = page.locator('ytcp-visibility-scheduler #time-of-day-container input');
  await timeIn.click(); await timeIn.fill(TIME); await timeIn.press('Enter');
  await page.waitForTimeout(800);
  const set = (await page.locator('ytcp-visibility-scheduler').innerText()).replace(/\n/g, ' ');
  let status = '';
  for (let i = 0; i < 30; i++) {
    status = await dlg.innerText().catch(() => '');
    if (/Checks complete/i.test(status)) break;
    await page.waitForTimeout(10000);
  }
  const note = (status.match(/Checks complete[^\n]*/i) || ['checks not complete'])[0];
  const link = (status.match(/https:\/\/youtube\.com\/shorts\/[\w-]+/) || [''])[0];
  if (!/No issues found/i.test(note)) return `HOLD (${note}) ${set} ${link}`;
  await page.locator('#done-button').click();
  await page.waitForTimeout(4000);
  return `SCHEDULED ${set} ${link}`;
}
