// One-off: rename ingne00/novel-dashboard -> lightnovel-dashboard (step-by-step, reports the page state).
const res = {};
const t = await openTab('https://github.com/ingne00/novel-dashboard/settings'); await sleep(6000);
const name = t.locator('input#rename-field, input[name="new_name"]').first();
await name.click(); await name.fill(''); await name.pressSequentially('lightnovel-dashboard', {delay: 40}); await sleep(3000);
await name.press('Enter'); await sleep(6000); res.afterEnter = t.url(); const btn = t.locator('button:visible').filter({hasText: /^\s*Rename\s*$/});
res.btns = await btn.count();
res.disabled = res.btns ? await btn.first().isDisabled() : null;
res.near = (await t.locator('body').innerText()).match(/Repository name[\s\S]{0,200}/)?.[0];
if (res.btns && !res.disabled) {
  await btn.first().click(); await sleep(3000);
  // possible confirm dialog
  const dlg = t.locator('[role=dialog] button, dialog button').filter({hasText: /rename|understand|I understand/i});
  res.dlg = await dlg.count();
  if (res.dlg) { await dlg.last().click(); await sleep(6000); }
  else await sleep(4000);
}
res.after = t.url();
console.log('@@GH ' + JSON.stringify(res));
