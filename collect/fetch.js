// Read-only page text fetcher. DATA.targets = [{key, url, from?, max?}]. Prints one '@@T {json}' line per page.
// g.until: regex to wait for (10s, then click g.click and 10s more). A page that comes back (nearly) empty is read once more (12/11: two novelpia pages came back empty).
for (const g of DATA.targets) {
  let out = null;
  for (let attempt = 1; attempt <= 2; attempt++) {
    try {
      const t = await openTab(g.url); await sleep(g.wait || 7000);
      let txt = await t.locator('body').innerText();
      for (let k = 0; g.until && k < 10 && !new RegExp(g.until).test(txt); k++) { await sleep(1000); txt = await t.locator('body').innerText(); }
      if (g.until && g.click && !new RegExp(g.until).test(txt)) {
        try { await t.getByText(g.click, {exact: true}).first().click({timeout: 3000}); } catch (e) {}
        for (let k = 0; k < 10 && !new RegExp(g.until).test(txt); k++) { await sleep(1000); txt = await t.locator('body').innerText(); }
      }
      if (g.from) { const i = txt.search(new RegExp(g.from)); if (i > 0) txt = txt.slice(i); }
      out = {key: g.key, url: t.url(), text: txt.slice(0, g.max || 4000)};
      await closeTab(t);
    } catch (e) { out = {key: g.key, url: g.url, error: e.message.slice(0, 200)}; }
    if (out.text && out.text.trim().length >= 100) break;
  }
  console.log('@@T ' + JSON.stringify(out));
}
