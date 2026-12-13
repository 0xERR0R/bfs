const records = JSON.parse(document.querySelector('#dataset').textContent)
  .map(([bfs, municipality, canton]) => ({ bfs, municipality, canton }));
const query = document.querySelector('#query');
const results = document.querySelector('#results');
const statusLine = document.querySelector('#status');
function update() {
  const matches = search(records, query.value);
  results.replaceChildren(...matches.map(row => {
    const item = document.createElement('li');
    const name = document.createElement('span');
    const number = document.createElement('b');
    name.textContent = displayName(row);
    number.textContent = row.bfs;
    item.append(name, number);
    return item;
  }));
  statusLine.textContent = !query.value.trim() ? '' : matches.length ? `Showing ${matches.length} ${matches.length === 1 ? 'match' : 'matches'}` : 'No municipalities found.';
}
query.addEventListener('input', update);
update();
