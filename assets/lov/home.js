/* Google rating strip above the header, all pages */
(() => {
  const head = document.querySelector('header');
  if (!head || document.querySelector('.g-rate')) return;
  const n = 5, l = document.documentElement.lang.slice(0, 2);
  const a = document.createElement('a');
  a.className = 'g-rate'; a.target = '_blank'; a.rel = 'noopener';
  a.href = 'https://www.google.com/maps?cid=17826133567465144116';
  a.textContent = '\u2605 5.0 \u00b7 ' + ({ ru: 'Отзывы в Google: ' + n, uz: 'Google sharhlari: ' + n }[l] || n + ' Google reviews');
  a.style.cssText = 'display:block;background:#0a1f5c;color:#f7f0e1;text-align:center;font:600 13px/1.4 Manrope,Inter,sans-serif;padding:7px 12px;text-decoration:none';
  head.before(a);
})();
/* bofuz.uz home page (Lovable design): slideshow, price form, filters, tours, mobile menu */
{
  const D = window.BOF_LOV || {};
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const fill = (t, o) => t.replace(/\{(\w+)\}/g, (_, k) => (o[k] ?? '') + '');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // hero slideshow
  const hero = $('main section');
  if (hero) {
    const imgs = $$('picture img', hero);
    const dots = $$('button[aria-current]', hero);
    const cap = $('p[aria-hidden="true"] span.truncate', hero);
    const btn = dots.length ? dots[dots.length - 1].nextElementSibling : null;
    const playSvg = btn ? btn.innerHTML : '';
    const pauseSvg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="size-4" aria-hidden="true"><rect x="14" y="3" width="5" height="18" rx="1"/><rect x="5" y="3" width="5" height="18" rx="1"/></svg>';
    let i = 0, playing = !reduce, timer = null;
    const show = (n) => {
      i = n;
      imgs.forEach((im, k) => {
        im.classList.toggle('opacity-100', k === i); im.classList.toggle('opacity-0', k !== i);
        im.classList.remove('kenburns');
        if (k === i && playing) { void im.offsetWidth; im.classList.add('kenburns'); }
      });
      dots.forEach((d, k) => {
        d.setAttribute('aria-current', k === i ? 'true' : 'false');
        const s = d.firstElementChild;
        s.classList.toggle('w-6', k === i); s.classList.toggle('bg-gold', k === i);
        s.classList.toggle('w-3', k !== i); s.classList.toggle('bg-ivory/50', k !== i);
      });
      if (cap && D.caps) cap.textContent = D.caps[i];
    };
    const setPlay = (on) => {
      playing = on; clearInterval(timer);
      if (on) timer = setInterval(() => { if (!document.hidden) show((i + 1) % imgs.length); }, 6500);
      if (btn) { btn.innerHTML = on ? pauseSvg : playSvg; }
      show(i);
    };
    dots.forEach((d, k) => d.addEventListener('click', () => { setPlay(false); show(k); }));
    if (btn) btn.addEventListener('click', () => setPlay(!playing));
    if (imgs.length > 1) setPlay(playing);
  }

  // price form
  const f = $('form#bron');
  if (f && D.items) {
    let n = 2;
    const sel = $('select', f), dt = $('input[type=date]', f);
    const nb = $('[data-testid=people]', f), big = $('[data-testid=price]', f), small = big && big.nextElementSibling;
    const tg = $('a[href^="https://t.me/"]', f), wa = $('a[href^="https://wa.me/"]', f);
    const t = new Date(); t.setDate(t.getDate() + 1); dt.min = t.toLocaleDateString('sv');
    const upd = () => {
      const it = D.items[sel.value] || { n: '', k: 'n' }, S = D.s, v = it.v || 0;
      let p;
      if (it.k === 'g') p = n <= it.cap ? { big: '$' + v, small: fill(S.c_group, { n, cap: it.cap }) } : { big: S.c_big_ask, small: fill(S.c_group_over, { cap: it.cap }) };
      else if (it.k === 'f') p = { big: fill(S.c_from_big, { t: v * n }), small: fill(S.c_from, { n, v }) };
      else if (it.k === 'x') p = { big: '$' + v * n, small: fill(S.c_exact, { n, v }) };
      else p = { big: S.c_big_ask, small: S.c_none };
      nb.textContent = n; big.textContent = p.big; if (small) small.textContent = p.small;
      const msg = encodeURIComponent(fill(S.msg, { x: it.n, n, d: dt.value ? S.msg_date + dt.value : '' }));
      tg.href = 'https://t.me/' + D.tg + '?text=' + msg; wa.href = 'https://wa.me/' + D.wa + '?text=' + msg;
    };
    const steps = $$('button[type=button]', f);
    if (steps[0]) steps[0].addEventListener('click', () => { n = Math.max(1, n - 1); upd(); });
    if (steps[1]) steps[1].addEventListener('click', () => { n = Math.min(50, n + 1); upd(); });
    sel.addEventListener('change', upd); dt.addEventListener('change', upd);
    f.addEventListener('submit', (e) => e.preventDefault());
    upd();
  }

  // excursions: city filter + show more
  const ex = $('#ekskursiyalar');
  if (ex) {
    const chips = $$('[role=group] button', ex), cards = $$('[data-testid=excursion-grid] > a', ex);
    const more = $('.mt-10 button', ex);
    let city = 'all', lim = 8;
    const on = 'bg-navy text-ivory shadow-card'.split(' '), off = 'text-muted-foreground hover:bg-accent hover:text-navy'.split(' ');
    const draw = () => {
      const list = cards.filter((c) => city === 'all' || (c.dataset.city || '').split(' ').includes(city));
      cards.forEach((c) => { c.hidden = true; });
      list.slice(0, lim).forEach((c) => { c.hidden = false; });
      if (more) more.hidden = list.length <= lim;
      chips.forEach((b, k) => {
        const a = (D.chips || [])[k] === city;
        b.setAttribute('aria-pressed', a ? 'true' : 'false');
        on.forEach((x) => b.classList.toggle(x, a)); off.forEach((x) => b.classList.toggle(x, !a));
      });
    };
    chips.forEach((b, k) => b.addEventListener('click', () => { city = (D.chips || [])[k] || 'all'; lim = 8; draw(); }));
    if (more) more.addEventListener('click', () => { lim += 8; draw(); });
    const h = location.hash.slice(1);
    if ((D.chips || []).includes(h)) city = h;
    draw();
  }

  // multi-day tours: arrows scroll the track
  const tr = $('#turlar');
  if (tr) {
    const track = $('.snap-x', tr), arrows = $$('button[type=button]', tr);
    arrows.forEach((b, k) => b.addEventListener('click', () => track.scrollBy({ left: (k ? 1 : -1) * (track.clientWidth / 3 + 8), behavior: 'smooth' })));
  }

  // mobile menu
  const hd = $('header'), mb = hd && $('button[aria-expanded]', hd), panel = hd && $('[data-mnav]', hd);
  if (mb && panel) {
    const set = (o) => { panel.hidden = !o; mb.setAttribute('aria-expanded', o ? 'true' : 'false'); };
    mb.addEventListener('click', (e) => { e.stopPropagation(); set(panel.hidden); });
    document.addEventListener('click', (e) => { if (!hd.contains(e.target)) set(false); });
  }
}
