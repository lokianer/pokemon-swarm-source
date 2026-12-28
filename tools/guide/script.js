// Shows one part of a page at a time. Without this script all parts are there, one below the other.
const parts = [...document.querySelectorAll('.text > section')], tabs = [...document.querySelectorAll('.tabs a')];
const field = document.querySelector('.find input'), none = document.querySelector('#none');

function show() {
  const word = field ? field.value.trim().toLowerCase() : '';
  const wanted = parts.find(part => '#' + part.id === decodeURIComponent(location.hash)) || parts[0];
  let any = false;
  for (const part of parts) {
    let here = false;
    for (const one of part.querySelectorAll('.evo')) { one.hidden = !!word && !one.textContent.toLowerCase().includes(word); here ||= !one.hidden; }
    part.hidden = word ? !here : tabs.length > 0 && part !== wanted;
    for (const other of part.querySelectorAll(':scope > :not(.evos):not(h2)')) other.hidden = !!word;
    any ||= here;
  }
  for (const tab of tabs) tab.toggleAttribute('aria-current', !word && tab.hash === '#' + wanted.id);
  if (none) none.hidden = !word || any;
}
addEventListener('hashchange', () => { if (field) field.value = ''; show(); });
field?.addEventListener('input', show);
if (tabs.length) for (const part of parts) part.style.scrollMarginTop = '100vh'; // a link to a part begins at the top of the page
for (const tab of tabs) tab.addEventListener('click', event => {
  event.preventDefault();
  if (field) field.value = '';
  history.replaceState(null, '', tab.hash);
  show();
});
show();

// A picture opens over the page. Without this script its link leads to the file.
const large = document.querySelector('dialog.large'), picture = large.querySelector('img');
for (const link of document.querySelectorAll('a.zoom')) link.addEventListener('click', event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey) return;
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
