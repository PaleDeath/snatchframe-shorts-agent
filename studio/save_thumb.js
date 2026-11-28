async (page) => {
  // Step 3 of the thumbnail flow: wait for the upload to process, click Save, confirm nothing is left unsaved.
  await page.waitForTimeout(4000);
  const save = page.locator('#save');
  if ((await save.getAttribute('aria-disabled')) === 'true') return 'NOTHING TO SAVE (upload not registered?)';
  await save.click();
  for (let i = 0; i < 15; i++) {
    await page.waitForTimeout(1000);
    if ((await save.getAttribute('aria-disabled')) === 'true') return 'SAVED';
  }
  return 'SAVE STILL ENABLED: check page';
}
