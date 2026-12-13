// Demo logic — fetch snapshots' canonical TSV once per source, cache in memory, answer locally. Never call an API.
const cache = {};
async function load(source) {
  if (!cache[source]) {
    const url = source === 'mime-db' ? '../data/mime-db/canonical.tsv' : '../data/public-suffix-list/canonical.tsv';
    const text = await (await fetch(url)).text();
    cache[source] = text.split('\n').filter(Boolean).map(l => l.split('\t'));
  }
  return cache[source];
}
function publicSuffix(rows, hostname) {
  const labels = hostname.toLowerCase().split('.');
  let best = null;
  for (const [rule, section, kind] of rows) {
    const rl = rule.replace(/^!/, '').split('.');
    if (rl.length > labels.length) continue;
    const tail = labels.slice(labels.length - rl.length);
    const match = rl.every((part, i) => part === '*' || part === tail[i]);
    // Longest match wins; at equal length an exception rule prevails over wildcard/plain (publicsuffix.org algorithm).
    if (match && (!best || rl.length > best.len || (rl.length === best.len && kind === 'exception'))) best = { rule, section, kind, len: rl.length };
  }
  if (!best) return { suffix: labels[labels.length - 1], rule: '(implicit *)' };
  if (best.kind === 'exception') return { suffix: labels.slice(labels.length - best.len + 1).join('.'), rule: best.rule, kind: best.kind };
  return { suffix: labels.slice(labels.length - best.len).join('.'), rule: best.rule, kind: best.kind, section: best.section };
}
document.getElementById('go').addEventListener('click', async () => {
  const source = document.getElementById('source').value;
  const q = document.getElementById('q').value.trim();
  const rows = await load(source);
  const out = document.getElementById('out');
  if (source === 'mime-db') {
    const byType = rows.find(r => r[0] === q);
    const byExt = rows.filter(r => r[4] && r[4].split(',').includes(q.replace(/^\./, '')));
    out.textContent = JSON.stringify(byType ? { mime_type: byType[0], source: byType[1], charset: byType[2], compressible: byType[3], extensions: byType[4] } : byExt.map(r => r[0]), null, 2);
  } else {
    out.textContent = JSON.stringify(publicSuffix(rows, q), null, 2);
  }
});
