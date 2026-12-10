// One-off: create public repo ingne00/novel-dashboard on github.com via the signed-in browser. Reports what it saw.
const res = {};
const t = await openTab('https://github.com/new'); await sleep(6000);
res.url = t.url();
if (/login/.test(res.url)) { console.log('@@GH ' + JSON.stringify(res) + ' NOLOGIN'); return; }
res.owner = (await t.locator('body').innerText()).match(/Owner[\s\S]{0,80}?(ingne00)/)?.[1] || null;
const name = t.locator('input#repository-name-input, input[name="repository[name]"], input[aria-label*="Repository name" i]').first();
await name.fill('novel-dashboard'); await sleep(2500);
const desc = t.locator('input[name="repository[description]"], input#repository-description-input, textarea[name="Description"], input[aria-label*="Description" i]').first();
if (await desc.count()) await desc.fill('웹소설 독자 반응 대시보드 (매일 자동 갱신)');
const pub = t.getByLabel(/Public/).first();
if (await pub.count()) { try { await pub.check(); } catch (e) { res.pubErr = e.message.slice(0, 80); } }
res.avail = (await t.locator('body').innerText()).match(/novel-dashboard is available|already exists[^\n]*/)?.[0] || null;
await t.getByRole('button', {name: /Create repository/}).last().click(); await sleep(8000);
res.after = t.url();
console.log('@@GH ' + JSON.stringify(res));
