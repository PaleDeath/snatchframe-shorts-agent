async (page) => {
  const TITLE = "Marlon Got Dragged Through Vice City Under a Helicopter in GTA 6 😳 #gta6 #marlon";
  const DESC = [
    "GTA 6 final mission spoilers. Marlon and the crew hang in a cargo net under a helicopter in a storm while tanks and choppers shoot at them, and the pilot keeps swinging them into skyscrapers. Would you trust Kevin to fly?",
    "",
    "Credit: Marlon — https://www.youtube.com/@Mar3LG",
    "Full stream: https://www.youtube.com/watch?v=0QcKebKpxEo",
    "",
    "#marlon #gta6 #gtavi #gta6finale #gaming"].join(String.fromCharCode(10));
  const dlg = page.locator('ytcp-uploads-dialog');
  await dlg.locator('#title-textarea #textbox').waitFor({ timeout: 60000 });
  await page.waitForTimeout(3000);
  if (await page.locator('text=Daily upload limit').count()) return 'LIMIT';
  await page.evaluate(() => document.querySelectorAll('#google-hats-survey').forEach(e => e.remove()));
  const t = dlg.locator('#title-textarea #textbox');
  await t.click(); await page.keyboard.press('Control+A'); await page.keyboard.press('Delete');
  await page.keyboard.insertText(TITLE);
  await dlg.locator('#description-textarea #textbox').click(); await page.keyboard.insertText(DESC);
  await dlg.locator('tp-yt-paper-radio-button[name=VIDEO_MADE_FOR_KIDS_NOT_MFK]').click();
  for (let i = 0; i < 3; i++) { await dlg.locator('#next-button').click(); await page.waitForTimeout(1500); }
  const link = ((await dlg.innerText()).match(/https:\/\/youtube\.com\/shorts\/[\w-]+/) || [''])[0];
  return 'AT VISIBILITY ' + link;
}
