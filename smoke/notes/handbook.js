const query = document.querySelector('#query');
const clear = document.querySelector('#clear');
const count = document.querySelector('#count');
const list = document.querySelector('#list');
const template = document.querySelector('#entry');

for (const entry of fieldEntries) {
  const article = template.content.firstElementChild.cloneNode(true);
  article.querySelector('.kind').textContent = entry.kind;
  article.querySelector('h2').textContent = entry.term;
  article.querySelector('.copy > p').textContent = entry.definition;
  article.querySelector('details p').textContent = entry.mark;
  list.append(article);
}

function filterEntries() {
  const needle = query.value.trim().toLocaleLowerCase('en');
  let matches = 0;
  for (const [i, entry] of fieldEntries.entries()) {
    const visible = `${entry.term} ${entry.kind}`.toLocaleLowerCase('en').includes(needle);
    const article = list.children[i];
    article.hidden = !visible;
    if (!visible) article.querySelector('details').open = false;
    if (visible) matches++;
  }
  clear.hidden = query.value.length === 0;
  count.textContent = matches === 0 ? 'No matching entries.' : `${matches} ${matches === 1 ? 'entry' : 'entries'}`;
}
query.addEventListener('input', filterEntries);
clear.addEventListener('click', () => { query.value = ''; filterEntries(); query.focus(); });
filterEntries();
