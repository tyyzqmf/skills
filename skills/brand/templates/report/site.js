// The web version as a site (report.py, web: site): show one chapter, open the menu group it belongs to,
// mark the section being read, and open the narrow-screen menu.
(() => {
  const body = document.body;
  const groups = [...document.querySelectorAll('.menu .grp')];
  const pages = [...document.querySelectorAll('.pg-body')];
  const button = document.querySelector('.menu-btn');
  let spy;
  // While charts mount, the other chapters keep their width but take no room (site.css); once every chart
  // has drawn they get the hidden attribute, so they are out of the page until opened, as a slide is.
  let settled = false;

  function watch(pg) {
    if (spy) spy.disconnect();
    const links = new Map([...document.querySelectorAll(`.grp[data-page="${pg.id}"] .subs a`)].map(a => [a.hash.slice(1), a]));
    links.forEach(a => a.removeAttribute('aria-current'));
    spy = new IntersectionObserver(entries => entries.forEach(e => {
      if (!e.isIntersecting) return;
      links.forEach(a => a.removeAttribute('aria-current'));
      links.get(e.target.id)?.setAttribute('aria-current', 'true');
    }), { rootMargin: '0px 0px -70% 0px' });
    pg.querySelectorAll('.sec').forEach(s => spy.observe(s));
  }

  function show() {
    const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    const pg = (target && target.closest('.pg-body')) || pages[0];
    pages.forEach(p => { p.classList.toggle('on', p === pg); if (settled) p.hidden = p !== pg; });
    groups.forEach(g => g.classList.toggle('on', g.dataset.page === pg.id));
    body.classList.remove('menu-open');
    button.setAttribute('aria-expanded', 'false');
    if (target && target !== pg) target.scrollIntoView(); else window.scrollTo(0, 0);
    watch(pg);
  }

  window.addEventListener('hashchange', show);
  // a link to where the reader already is changes no hash: it still closes the menu and goes there
  document.querySelector('.side').addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    if (a && a.hash === location.hash) { e.preventDefault(); show(); }
  });
  button.addEventListener('click', () => button.setAttribute('aria-expanded', body.classList.toggle('menu-open')));
  show();
  // the browser jumps to the fragment once the page has loaded: put the chapter back at its top (or the section)
  window.addEventListener('load', () => requestAnimationFrame(show));
  const charts = document.querySelector('[data-mq-chart]');
  const settle = () => {
    if (charts && window.MQ_CHARTS_READY !== true) return setTimeout(settle, 100);
    settled = true;
    pages.forEach(p => { p.hidden = !p.classList.contains('on'); });  // no scroll: the reader may have moved on
  };
  settle();
})();
