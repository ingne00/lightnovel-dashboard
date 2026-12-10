// Read-only page text fetcher. DATA.targets = [{key, url, from?, max?}]. Prints one '@@T {json}' line per page.
for (const g of DATA.targets) {
  try {
    const t = await openTab(g.url); await sleep(g.wait || 7000);
    let txt = await t.locator('body').innerText();
    if (g.from) { const i = txt.search(new RegExp(g.from)); if (i > 0) txt = txt.slice(i); }
    console.log('@@T ' + JSON.stringify({key: g.key, url: t.url(), text: txt.slice(0, g.max || 4000)}));
    await closeTab(t);
  } catch (e) { console.log('@@T ' + JSON.stringify({key: g.key, url: g.url, error: e.message.slice(0, 200)})); }
}
