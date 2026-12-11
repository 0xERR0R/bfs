const fold = text => text.trim().toLowerCase().normalize('NFD').replace(/\p{M}/gu, '');

function displayName(row) {
  const suffix = ` (${row.canton})`;
  return row.municipality.endsWith(suffix) ? row.municipality : row.municipality + suffix;
}

function search(rows, query) {
  const q = fold(query);
  if (!q) return [];
  const numeric = /^\d+$/.test(q);
  function rank(row) {
    if (numeric) return row.bfs === q ? 0 : row.bfs.startsWith(q) ? 1 : Infinity;
    const name = fold(row.municipality);
    if (name === q) return 0;
    let best = name.includes(q) ? 2 : Infinity;
    for (const word of [name, ...name.split(/[\s/'’-]+/)]) {
      if (word.startsWith(q)) return 1;
      if (best === 2 || q.length < 3 || word.length < q.length - 1) continue;
      let i = 0;
      while (i < q.length && word[i] === q[i]) i++;
      const suffix = word.slice(i);
      if (suffix.slice(1).startsWith(q.slice(i)) || suffix.startsWith(q.slice(i+1)) || suffix.slice(1).startsWith(q.slice(i+1))) {
        best = Math.min(best, 3 + 1 / (1 + i));
      }
    }
    return best;
  }
  return rows.map(row => ({row, score: rank(row)})).filter(item => Number.isFinite(item.score))
    .sort((a,b) => a.score - b.score || a.row.municipality.localeCompare(b.row.municipality, 'de-CH') || a.row.bfs - b.row.bfs)
    .slice(0,5).map(item => item.row);
}

if (typeof module !== 'undefined') module.exports = {search, displayName};
