/* Swipe rows for building pages.
 *
 * Turns a page's floor-plan cards and its photo gallery into rows that scroll
 * left and right (swipe on phones, arrows on computers). The cards themselves
 * are not touched, so their own click handlers, lightboxes and filters keep
 * working; this only wraps them.
 *
 * Every building page loads this one file, whatever its own markup, so the
 * selectors below cover each page family.
 */
(function () {
  // [selector for the cards, kind]; consecutive cards that share a parent form one row
  var PLAN = [
    '.plans-sec:not(#featured) .plan-grid > figure.plan',   // generated pages + Alba
    '.fp-grid > .fp-card',                                    // Concord, The Grand, The Well, 11 Yorkville, UCE
    '.fp-row',                                                // King Toronto
    '.plan-card'                                              // King Toronto Penthouse
  ];
  var PHOTO = [
    '#gallery .gal > .gal-item',                              // generated pages
    '.gallery > .gallery-item',                               // Concord, The Grand
    '.gallery > div',                                         // 11 Yorkville
    '.gallery-grid > img'                                     // The Well, King Toronto Penthouse
  ];
  var HEADER = '.plan-group';   // a collection heading inside a plan grid starts a new row

  var css = [
    '.sw-host { display: block !important; background: none !important; border: 0 !important; gap: 0 !important; }',
    '.sw-wrap { position: relative; grid-column: 1 / -1; min-width: 0; margin: 0 0 2rem; }',
    '.sw-wrap:not(:has(.sw-row > :not([hidden]))) { display: none; }',
    '.sw-row { display: flex !important; gap: 16px; overflow-x: auto; scroll-snap-type: x mandatory; scroll-behavior: smooth;',
    '  -webkit-overflow-scrolling: touch; overscroll-behavior-x: contain; scrollbar-width: none; padding: 2px 2px 6px; }',
    '.sw-row::-webkit-scrollbar { display: none; }',
    '.sw-row > * { flex: 0 0 var(--sw-w); width: var(--sw-w); max-width: none !important; margin: 0 !important; scroll-snap-align: start; min-width: 0; }',
    '.sw-row > [hidden] { display: none !important; }',
    '.sw-plans { --sw-w: calc((100% - 48px) / 4); }',
    '.sw-photos { --sw-w: calc((100% - 16px) / 2); }',
    '@media (max-width: 1100px) { .sw-plans { --sw-w: calc((100% - 32px) / 3); } }',
    '@media (max-width: 760px) { .sw-plans, .sw-photos { --sw-w: 86%; } .sw-row { gap: 12px; } }',
    /* hand-built cards were laid out as table cells or wide rows; give them a card look in a row */
    '.sw-row > .fp-card { background: #fff; border: 1px solid rgba(0,0,0,0.09); border-radius: 8px; overflow: hidden; }',
    /* big feature cards (King Toronto Penthouse) keep their own look, just stacked, two to a view */
    '.sw-row > .plan-card { flex-direction: column; }',
    '.sw-row > .plan-card > * { width: 100% !important; }',
    '.sw-plans.sw-wide { --sw-w: calc((100% - 16px) / 2); }',
    '.sw-row > .fp-row { display: flex !important; flex-direction: column; background: #fff; border: 1px solid rgba(0,0,0,0.09); border-radius: 8px; overflow: hidden; }',
    '.sw-row > .fp-row::after { display: none !important; }',
    '.sw-row > .fp-row > * { border-right: 0 !important; }',
    /* photos: one even height so the row reads as a strip */
    '.sw-photos .sw-row > * { grid-row: auto !important; grid-column: auto !important; height: auto !important; border-radius: 8px; overflow: hidden; }',
    '.sw-photos .sw-row img { width: 100% !important; height: auto !important; aspect-ratio: 4 / 3; object-fit: cover; display: block; }',
    '.sw-photos .sw-row > img { border-radius: 8px; }',
    /* arrows */
    '.sw-btn { position: absolute; top: var(--sw-mid, 40%); transform: translateY(-50%); z-index: 3; width: 40px; height: 40px; border-radius: 50%;',
    '  border: 0; background: rgba(255,255,255,0.95); color: #0e1626; font-size: 22px; line-height: 40px; text-align: center; cursor: pointer;',
    '  box-shadow: 0 2px 10px rgba(0,0,0,0.18); padding: 0; transition: opacity 0.2s; }',
    '.sw-prev { left: 6px; } .sw-next { right: 6px; }',
    '.sw-btn[disabled] { opacity: 0; pointer-events: none; }',
    '.sw-count { text-align: right; margin-top: 6px; color: #7b7466; font: 500 12px/1.2 Outfit, system-ui, sans-serif; letter-spacing: 0.04em; }',
    '@media (max-width: 760px) { .sw-btn { width: 34px; height: 34px; line-height: 34px; font-size: 19px; } }',
    '@media (max-width: 760px) { .sw-plans.sw-wide { --sw-w: 86%; } }',
    '@keyframes sw-nudge { 0%,100% { transform: translateX(0); } 40% { transform: translateX(-26px); } }',
    '.sw-row.sw-nudge > :first-child { animation: sw-nudge 0.9s ease 1; }'
  ].join('\n');

  function onlyGaps(a, b) {           // nothing but whitespace/comments between two siblings
    for (var n = a.nextSibling; n && n !== b; n = n.nextSibling) {
      if (n.nodeType === 1) return false;
      if (n.nodeType === 3 && n.textContent.trim()) return false;
    }
    return true;
  }

  function runs(list) {
    var out = [], cur = null, last = null;
    list.forEach(function (el) {
      if (el.closest('.sw-row')) return;
      if (cur && last.parentNode === el.parentNode && onlyGaps(last, el)) cur.push(el);
      else out.push(cur = [el]);
      last = el;
    });
    return out;
  }

  function build(items, kind) {
    var first = items[0], host = first.parentNode;
    var wrap = document.createElement('div'); wrap.className = 'sw-wrap sw-' + kind + (first.matches('.plan-card') ? ' sw-wide' : '');
    var row = document.createElement('div'); row.className = 'sw-row';
    var prev = document.createElement('button'); prev.className = 'sw-btn sw-prev'; prev.type = 'button';
    prev.setAttribute('aria-label', 'Previous'); prev.innerHTML = '&lsaquo;';
    var next = document.createElement('button'); next.className = 'sw-btn sw-next'; next.type = 'button';
    next.setAttribute('aria-label', 'Next'); next.innerHTML = '&rsaquo;';
    var count = document.createElement('div'); count.className = 'sw-count';
    host.insertBefore(wrap, first);
    wrap.appendChild(row); wrap.appendChild(prev); wrap.appendChild(next); wrap.appendChild(count);
    items.forEach(function (el) { row.appendChild(el); });

    // a host that only held these cards (and collection headings) stops being a grid
    var kids = Array.prototype.filter.call(host.children, function (c) { return c !== wrap; });
    if (kids.every(function (c) { return c.matches(HEADER) || c.classList.contains('sw-wrap'); })) host.classList.add('sw-host');

    function shown() { return Array.prototype.filter.call(row.children, function (c) { return !c.hidden && c.offsetParent !== null; }); }
    function step() { var s = shown(); return s.length > 1 ? s[1].offsetLeft - s[0].offsetLeft : row.clientWidth; }
    function update() {
      var s = shown(), max = row.scrollWidth - row.clientWidth - 2;
      prev.disabled = row.scrollLeft <= 2;
      next.disabled = row.scrollLeft >= max;
      var w = step() || 1, i = Math.min(s.length, Math.round(row.scrollLeft / w) + 1);
      count.textContent = s.length > 1 ? i + ' of ' + s.length + (i < s.length ? '  \u00b7  swipe \u203a' : '') : '';
      count.style.display = s.length > 1 ? '' : 'none';
      // centre the arrows on the pictures, not the text under them
      var pic = s[0] && s[0].querySelector('img, picture, .fp-image, .plan-media, .fp-row-image');
      if (pic && pic.offsetHeight) {
        var pr = pic.getBoundingClientRect(), wr = wrap.getBoundingClientRect();
        wrap.style.setProperty('--sw-mid', Math.round(pr.top + pr.height / 2 - wr.top) + 'px');
      }
    }
    prev.addEventListener('click', function (e) { e.stopPropagation(); row.scrollBy({ left: -step(), behavior: 'smooth' }); });
    next.addEventListener('click', function (e) { e.stopPropagation(); row.scrollBy({ left: step(), behavior: 'smooth' }); });
    row.addEventListener('scroll', function () { window.requestAnimationFrame(update); }, { passive: true });
    window.addEventListener('resize', update);
    window.addEventListener('load', update);
    // filters hide cards ([hidden] or an inline display:none): when the set of
    // visible cards changes, start the row over and recount
    var seen = shown().length;
    var mo = new MutationObserver(function () {
      var n = shown().length;
      if (n !== seen) { seen = n; row.scrollLeft = 0; }
      update();
    });
    Array.prototype.forEach.call(row.children, function (c) { mo.observe(c, { attributes: true, attributeFilter: ['hidden', 'style'] }); });
    // a little nudge the first time the row comes into view, so people see it moves
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return;
        io.disconnect();
        if (row.scrollLeft > 2 || shown().length < 2) return;
        row.classList.add('sw-nudge');
        setTimeout(function () { row.classList.remove('sw-nudge'); }, 1000);
      }, { threshold: 0.6 });
      io.observe(row);
    }
    update();
    return row;
  }

  function init() {
    var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    [[PLAN, 'plans'], [PHOTO, 'photos']].forEach(function (pair) {
      pair[0].forEach(function (sel) {
        var list = Array.prototype.slice.call(document.querySelectorAll(sel));
        runs(list).forEach(function (r) { if (r.length > 1) build(r, pair[1]); });
      });
    });
    // a shared link to one plan (?plan=...) — bring that card into view inside its row
    var want = new URLSearchParams(location.search).get('plan');
    var el = want && document.getElementById('plan-' + want);
    var row = el && el.closest('.sw-row');
    if (row) {
      var go = function () { row.scrollLeft = el.offsetLeft - row.offsetLeft - 2; };
      go(); window.addEventListener('load', go); setTimeout(go, 700);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
