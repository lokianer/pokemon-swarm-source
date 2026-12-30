// Shows one part of a page at a time, and long lists in pages. Without this script everything is there, one below the other.
// The address holds what is shown: ?q= the search, ?page=, ?size= entries on a page, and as #anchor the part or a single entry.
const box = document.querySelector('.text'), parts = [...document.querySelectorAll('.text > section')], tabs = [...document.querySelectorAll('.tabs a')];
const field = document.querySelector('.find input'), none = document.querySelector('#none'), model = document.querySelector('#pager');
const lists = '.evos, .long', narrow = matchMedia('(max-width:44rem)');
const entries = [...document.querySelectorAll('.text .evo, .text .long tbody tr')].map(node => ({ node, part: node.closest('section'), text: node.textContent.toLowerCase() }));
const pagers = model ? [0, 1].map(() => model.content.firstElementChild.cloneNode(true)) : [];
const choice = pagers[0]?.querySelector('select'), sizes = choice ? [...choice.options].map(one => +one.value) : [], usual = +choice?.value;
let part = parts[0], entry = null, page = 1, pages = 1, size = usual, waiting = 0;

const word = () => field ? field.value.trim().toLowerCase() : '';
const plain = event => !(event.ctrlKey || event.metaKey || event.shiftKey || event.altKey);

function read() {
  const asked = new URLSearchParams(location.search);
  let anchor = null;
  try { anchor = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch { /* not a valid anchor */ }
  if (field) field.value = asked.get('q') || '';
  size = sizes.includes(+asked.get('size')) ? +asked.get('size') : usual;
  page = Math.max(1, parseInt(asked.get('page')) || 1);
  entry = !word() && entries.find(one => one.node === anchor) || null;
  part = entry?.part || parts.find(one => one === anchor) || parts[0];
}

function address(number) {
  const asked = new URLSearchParams();
  if (word()) asked.set('q', field.value.trim());
  if (number > 1) asked.set('page', number);
  if (size !== usual) asked.set('size', size);
  const query = asked.toString();
  return location.pathname + (query && '?' + query) + (part !== parts[0] || location.hash ? '#' + part.id : '');
}

function keep(how) {
  clearTimeout(waiting);
  if (address(page) !== location.pathname + location.search + location.hash) history[how](null, '', address(page));
}

/** The numbers to show: always the first, the last and those around the current one, and always equally many. 0 is a gap. */
function numbers() {
  const room = narrow.matches ? 5 : 7, row = (from, count) => Array.from({ length: count }, (_, i) => from + i);
  if (pages <= room) return row(1, pages);
  if (page < room - 2) return [...row(1, room - 2), 0, pages];
  if (page > pages - room + 3) return [1, 0, ...row(pages - room + 3, room - 2)];
  return [1, 0, ...row(page - (room - 5) / 2, room - 4), 0, pages];
}

function link(node, number) {
  if (number < 1 || number > pages) node.removeAttribute('href'); else node.href = address(number);
  node.toggleAttribute('data-off', !node.hasAttribute('href'));
  node.dataset.page = number;
}

function draw(shown, count) {
  const from = (page - 1) * size + 1, to = Math.min(page * size, count), text = model.dataset.count.replace('{some}', from < to ? from + '–' + to : to).replace('{all}', count);
  pagers.forEach((pager, i) => {
    pager.hidden = !count || i > 0 && pages < 2 || !word() && count <= sizes[0];
    pager.querySelector('nav').hidden = pages < 2;
    if (i) pager.querySelector('label')?.remove(); else pager.querySelector('label').hidden = count <= sizes[0];
    if (pager.firstElementChild.textContent !== text) pager.firstElementChild.textContent = text;
    pager.querySelector('ol').replaceChildren(...numbers().map(number => {
      const item = document.createElement('li');
      if (!number) { item.textContent = '…'; return item; }
      const to = item.appendChild(document.createElement('a'));
      to.textContent = number; to.setAttribute('aria-label', model.dataset.page + ' ' + number); link(to, number);
      if (number === page) to.setAttribute('aria-current', 'page');
      return item;
    }));
    const [back, next] = pager.querySelectorAll('.turn'); link(back, page - 1); link(next, page + 1);
  });
  if (!shown.length) return;
  const all = [...part.querySelectorAll(lists)], top = word() ? shown[0].part : all[0], end = word() ? shown.at(-1).part : all.at(-1);
  if (pagers[0].nextElementSibling !== top) top.before(pagers[0]);
  if (end.nextElementSibling !== pagers[1]) end.after(pagers[1]);
}

function show() {
  const wanted = word(), found = entries.filter(one => wanted ? one.text.includes(wanted) : one.part === part);
  pages = Math.max(1, Math.ceil(found.length / size));
  page = entry ? Math.floor(found.indexOf(entry) / size) + 1 : Math.min(page, pages);
  const shown = found.slice((page - 1) * size, page * size), visible = new Set(shown), among = new Set(shown.map(one => one.part));
  for (const one of entries) one.node.hidden = !visible.has(one);
  for (const one of parts) {
    one.hidden = wanted ? !among.has(one) : tabs.length > 0 && one !== part;
    for (const other of one.children) if (!other.matches(lists + ', h2, .pager')) other.hidden = !!wanted;
  }
  for (const tab of tabs) if (!wanted && tab.hash === '#' + part.id) tab.setAttribute('aria-current', 'true'); else tab.removeAttribute('aria-current');
  if (none) none.hidden = !wanted || found.length > 0;
  if (model) draw(shown, found.length);
}

function turn(event) {
  const to = event.target.closest('a');
  if (!to?.href || !plain(event)) return;
  event.preventDefault();
  const turned = to.matches('.turn') && to.rel;
  entry = null; page = +to.dataset.page;
  keep('pushState'); show();
  // The focus goes to the same place in the upper row, so that several pages can be turned one after the other.
  const same = turned && pagers[0].querySelector(`[rel=${turned}][href]`) || pagers[0].querySelector('[aria-current]');
  same.focus({ preventScroll: true });
  if (pagers[0].getBoundingClientRect().top < 0) pagers[0].scrollIntoView();
}
for (const pager of pagers) pager.addEventListener('click', turn);
pagers[0]?.firstElementChild.setAttribute('role', 'status');
choice?.addEventListener('change', () => {
  const first = (page - 1) * size;
  size = +choice.value; page = Math.floor(first / size) + 1; entry = null;
  keep('replaceState'); show();
});
narrow.addEventListener('change', show);

let had = false; // the first letter of a search is a step for the back button, the others are not
field?.addEventListener('input', () => {
  entry = null; page = 1;
  if (word() && !had) keep('pushState'); else { clearTimeout(waiting); waiting = setTimeout(keep, 250, 'replaceState'); }
  had = !!word(); show();
});
for (const tab of tabs) tab.addEventListener('click', event => {
  if (!plain(event)) return;
  event.preventDefault();
  clearTimeout(waiting);
  if (field) field.value = '';
  had = false; entry = null; page = 1; part = parts.find(one => '#' + one.id === tab.hash);
  if (address(1) !== location.pathname + location.search + location.hash) history.pushState(null, '', address(1).split('#')[0] + tab.hash);
  show();
});

function load() { clearTimeout(waiting); read(); had = !!word(); if (choice) choice.value = size; show(); }
addEventListener('popstate', load);
if (tabs.length) for (const one of parts) one.style.scrollMarginTop = '200vh'; // a link to a part begins at the top of the page
load();
box?.classList.add('ready');
if (performance.getEntriesByType('navigation')[0]?.type === 'navigate') (entry?.node || page > 1 && pagers[0])?.scrollIntoView?.();

// A picture opens over the page. Without this script its link leads to the file.
const large = document.querySelector('dialog.large'), picture = large.querySelector('img');
for (const link of document.querySelectorAll('a.zoom')) link.addEventListener('click', event => {
  if (!plain(event)) return;
  event.preventDefault();
  const small = link.querySelector('img');
  picture.src = link.href;
  picture.alt = small.alt;
  picture.style.setProperty('--shape', small.width / small.height);
  picture.width = small.getAttribute('width'); picture.height = small.getAttribute('height');
  large.querySelector('p').textContent = small.alt;
  large.showModal();
});
large.addEventListener('click', () => large.close()); // anywhere, the button too
