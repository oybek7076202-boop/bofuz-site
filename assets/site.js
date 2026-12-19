/* bofuz.uz: booking form -> Telegram (WhatsApp when switched on), catalog filters, menu close */
{
  // booking forms build a ready request message
  for (const f of document.querySelectorAll('form.book')) {
    const d = f.querySelector('input[type=date]');
    if (d) { const t = new Date(); t.setDate(t.getDate() + 1); d.min = t.toLocaleDateString('sv'); }
    f.addEventListener('submit', ev => {
      ev.preventDefault();
      const v = n => (f.elements[n] && f.elements[n].value || '').trim();
      const err = f.querySelector('.f-err');
      if (!v('date') || !v('people') || !v('name')) { err.textContent = f.dataset.need; err.hidden = false; return; }
      err.hidden = true;
      const trip = f.dataset.trip || v('trip');
      const L = k => f.dataset['l' + k];
      const lines = [f.dataset.msg];
      if (trip) lines.push(L('Trip') + ': ' + trip);
      lines.push(L('Date') + ': ' + v('date'), L('People') + ': ' + v('people'), L('Name') + ': ' + v('name'), L('Lang') + ': ' + v('lang'));
      if (v('note')) lines.push(L('Note') + ': ' + v('note'));
      lines.push(location.href.split('#')[0]);
      const text = lines.join('\n');
      // show the ready request on the page and copy it, so nothing is lost if Telegram drops the text
      const done = f.querySelector('.f-done');
      if (done) {
        done.querySelector('.f-text').textContent = text;
        const t = done.querySelector('.f-open-tg'); if (t) t.href = 'https://t.me/' + f.dataset.tg + '?text=' + encodeURIComponent(text);
        const w = done.querySelector('.f-open-wa'); if (w) w.href = 'https://wa.me/' + f.dataset.wa + '?text=' + encodeURIComponent(text);
        done.hidden = false;
        done.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      }
      try { navigator.clipboard && navigator.clipboard.writeText(text).catch(() => {}); } catch (e) {}
      try { if (typeof ym === 'function' && window.BOF_YM) ym(window.BOF_YM, 'reachGoal', 'request_sent'); } catch (e) {}
      const viaWa = ev.submitter && ev.submitter.value === 'wa' && f.dataset.wa;
      window.open(viaWa ? 'https://wa.me/' + f.dataset.wa + '?text=' + encodeURIComponent(text) : 'https://t.me/' + f.dataset.tg + '?text=' + encodeURIComponent(text), '_blank', 'noopener');
    });
  }
  // catalog filters
  const cat = document.querySelector('[data-catalog]');
  if (cat) {
    const state = { city: '', type: '' };
    const cards = [...cat.querySelectorAll('.card')];
    const count = cat.querySelector('[data-count]');
    const apply = () => {
      let n = 0;
      for (const c of cards) {
        const ok = (!state.city || c.dataset.city.split(' ').includes(state.city)) && (!state.type || c.dataset.type === state.type);
        c.hidden = !ok; if (ok) n++;
      }
      count.textContent = n;
    };
    cat.addEventListener('click', ev => {
      const b = ev.target.closest('.chip'); if (!b) return;
      state[b.dataset.f] = b.dataset.v;
      for (const x of cat.querySelectorAll('.chip[data-f="' + b.dataset.f + '"]')) x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
      apply();
    });
    const h = location.hash.slice(1);
    if (h) { const b = cat.querySelector('.chip[data-f="city"][data-v="' + h + '"]'); if (b) b.click(); }
  }
  // close mobile menu on outside click
  const m = document.querySelector('.mnav');
  if (m) document.addEventListener('click', ev => { if (m.open && !m.contains(ev.target)) m.open = false; });
}

/* premium homepage: video question, price widget, route, city chips, tours drag */
{
  const D = window.BOF_HOME;
  const vid = document.querySelector('.vhero-v');
  if (D && vid) {
    const city = document.querySelector('.vh-city'), cap = document.querySelector('.vhero-cap');
    let si = 0;
    const sync = () => {
      const i = Math.min(D.segs.length - 1, Math.floor(((vid.currentTime || 0) + 0.4) / 3.2));
      if (i === si) return; si = i; cap.textContent = D.segs[i][1];
      if (city.textContent !== D.segs[i][0]) { city.classList.add('out'); setTimeout(() => { city.textContent = D.segs[i][0]; city.classList.remove('out'); }, 450); }
    };
    vid.addEventListener('timeupdate', sync);
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) vid.pause();
  }
  const pw = document.querySelector('form.pw');
  if (D && pw) {
    let n = 2; const S = D.s, f = (t, o) => t.replace(/\{(\w+)\}/g, (_, k) => o[k]);
    const sel = pw.elements.x, dt = pw.elements.d, nb = pw.querySelector('.pw-n'), pv = pw.querySelector('.pw-pv');
    const tgb = pw.querySelector('.btn.tg'), wab = pw.querySelector('.btn.wa');
    const t = new Date(); t.setDate(t.getDate() + 1); dt.min = t.toLocaleDateString('sv');
    const upd = () => {
      const it = D.items[sel.value]; nb.textContent = n; let big = '', small = '';
      if (it.k === 'g') { if (n <= it.cap) { big = '$' + it.v; small = f(S.c_group, { n, cap: it.cap }); } else { big = S.c_big_ask; small = f(S.c_group_over, { cap: it.cap }); } }
      else if (it.k === 'f') { big = f(S.c_from_big, { t: it.v * n }); small = f(S.c_from, { n, v: it.v }); }
      else if (it.k === 'x') { big = '$' + it.v * n; small = f(S.c_exact, { n, v: it.v }); }
      else { big = S.c_big_ask; small = S.c_none; }
      pv.querySelector('b').textContent = big; pv.querySelector('span').textContent = small;
      const msg = f(S.msg, { x: it.n, n, d: dt.value ? S.msg_date + dt.value : '' });
      tgb.href = 'https://t.me/' + D.tg + '?text=' + encodeURIComponent(msg);
      if (wab && D.wa) wab.href = 'https://wa.me/' + D.wa + '?text=' + encodeURIComponent(msg);
    };
    pw.addEventListener('click', e => { const b = e.target.closest('[data-d]'); if (b) { n = Math.max(1, Math.min(50, n + +b.dataset.d)); upd(); } });
    sel.addEventListener('change', upd); dt.addEventListener('change', upd); pw.addEventListener('submit', e => e.preventDefault()); upd();
  }
  const route = document.querySelector('.route');
  if (route) {
    const fill = route.querySelector('.route-fill'), stops = [...route.querySelectorAll('.rt-stop')];
    const rs = () => {
      const r = route.getBoundingClientRect(); let p = (innerHeight * 0.75 - r.top) / (r.height * 0.6); p = Math.max(0, Math.min(1, p));
      fill.style.setProperty('--p', p); stops.forEach((s, i) => s.classList.toggle('lit', p >= i / (stops.length - 1) - 0.02 || p > 0.98));
    };
    addEventListener('scroll', rs, { passive: true }); rs();
  }
  const chips = document.querySelector('.achips');
  if (chips) {
    const cards = [...document.querySelectorAll('.acard')], more = document.querySelector('.amore .btn.line');
    let cat = 'all', lim = 8;
    const draw = () => {
      let k = 0; const list = cards.filter(c => cat === 'all' || c.dataset.city.split(' ').includes(cat));
      cards.forEach(c => { c.classList.add('hide'); c.classList.remove('later'); });
      list.forEach(c => { if (k++ < lim) c.classList.remove('hide'); });
      more.hidden = list.length <= lim;
    };
    chips.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; chips.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); cat = b.dataset.c; lim = 8; draw(); });
    more.addEventListener('click', () => { lim += 8; draw(); }); draw();
  }
  const tk = document.querySelector('.ttrack');
  if (tk) {
    document.querySelectorAll('.tarw button').forEach(b => b.addEventListener('click', () => tk.scrollBy({ left: +b.dataset.d * 430, behavior: 'smooth' })));
    let down = false, sx = 0, sl = 0, moved = false;
    tk.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') return; down = true; moved = false; sx = e.clientX; sl = tk.scrollLeft; });
    addEventListener('pointermove', e => { if (!down) return; const dx = e.clientX - sx; if (Math.abs(dx) > 4) { moved = true; tk.classList.add('drag'); } tk.scrollLeft = sl - dx; });
    addEventListener('pointerup', () => { if (!down) return; down = false; tk.classList.remove('drag'); });
    tk.addEventListener('click', e => { if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; } }, true);
  }
}
