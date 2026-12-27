/* Search and filters for demos/housing-datasets.html. Without JavaScript the full list still works. */
(function () {
  'use strict';
  const q = document.getElementById('dd-search');
  const theme = document.getElementById('dd-theme');
  const access = document.getElementById('dd-access');
  const status = document.getElementById('dd-status');
  const groups = Array.from(document.querySelectorAll('.dd-theme'));
  if (!q || !theme || !access || !status) return;
  const items = groups.map(g => Array.from(g.querySelectorAll('.dd-item')).map(el => ({ el, text: el.textContent.toLowerCase(), access: el.dataset.access })));
  const total = items.reduce((n, g) => n + g.length, 0);
  document.getElementById('dd-controls').hidden = false;

  function apply() {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    const filtering = words.length > 0 || theme.value !== '' || access.value !== '';
    let shown = 0;
    groups.forEach((g, i) => {
      let n = 0;
      items[i].forEach(it => {
        const ok = (!theme.value || g.dataset.theme === theme.value) && (!access.value || it.access === access.value) && words.every(w => it.text.includes(w));
        it.el.hidden = !ok;
        if (ok) n += 1;
      });
      g.hidden = n === 0;
      g.open = filtering && n > 0;
      g.querySelector('.dd-count').textContent = n === items[i].length ? '(' + n + ')' : '(' + n + ' of ' + items[i].length + ')';
      shown += n;
    });
    status.textContent = shown === 0 ? 'Nothing matches. Try fewer words, or set the filters back to “All”.'
      : filtering ? 'Showing ' + shown + ' of ' + total + '.' : 'All ' + total + ' are listed. Open a theme, or search.';
  }
  q.addEventListener('input', apply);
  theme.addEventListener('change', apply);
  access.addEventListener('change', apply);
  apply();
})();
