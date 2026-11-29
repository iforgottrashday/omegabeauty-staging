// Omega Beauty & Wellness — shared site script (menu, dropdowns, gallery lightbox, promo code copy, reveal, booking-click tracking)
(() => {
  const nav = document.getElementById('nav');
  const btn = document.querySelector('.menu-btn');
  if (nav && btn) {
    btn.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      if (open) nav.style.top = Math.max(0, document.querySelector('.site-head').getBoundingClientRect().bottom) + 'px';
      btn.setAttribute('aria-expanded', open);
      btn.querySelector('span').textContent = open ? 'Close' : 'Menu';
      document.body.classList.toggle('menu-open', open);
    });
  }
  // Dropdowns: click/tap toggles (hover handles desktop mice)
  document.querySelectorAll('.nav > li > button').forEach(b => {
    b.addEventListener('click', () => {
      const li = b.parentElement;
      const open = !li.classList.contains('open');
      document.querySelectorAll('.nav > li.open').forEach(x => { if (x !== li) { x.classList.remove('open'); x.querySelector('button').setAttribute('aria-expanded', 'false'); } });
      li.classList.toggle('open', open);
      b.setAttribute('aria-expanded', open);
    });
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') document.querySelectorAll('.nav > li.open').forEach(x => { x.classList.remove('open'); x.querySelector('button').setAttribute('aria-expanded', 'false'); });
  });

  // Gallery lightbox
  const gal = document.querySelectorAll('.gallery button, .bento button');
  if (gal.length) {
    const box = document.createElement('div');
    box.className = 'lightbox';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-label', 'Photo viewer');
    box.innerHTML = '<img alt=""><figcaption></figcaption><button class="x" aria-label="Close">×</button><button class="prev" aria-label="Previous photo">‹</button><button class="next" aria-label="Next photo">›</button>';
    document.body.appendChild(box);
    const img = box.querySelector('img');
    let i = 0, last = null;
    const cap = box.querySelector('figcaption');
    const show = n => { i = (n + gal.length) % gal.length; const b = gal[i]; img.src = b.dataset.full; img.alt = b.querySelector('img').alt; cap.textContent = img.alt; };
    const close = () => { box.classList.remove('open'); if (last) last.focus(); };
    gal.forEach((b, n) => b.addEventListener('click', () => { last = b; show(n); box.classList.add('open'); box.querySelector('.x').focus(); }));
    box.querySelector('.x').onclick = close;
    box.querySelector('.prev').onclick = () => show(i - 1);
    box.querySelector('.next').onclick = () => show(i + 1);
    box.addEventListener('click', e => { if (e.target === box) close(); });
    document.addEventListener('keydown', e => {
      if (!box.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowLeft') show(i - 1);
      if (e.key === 'ArrowRight') show(i + 1);
    });
  }

  // Copy promo code
  document.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); const t = b.textContent; b.textContent = 'Copied'; setTimeout(() => b.textContent = t, 1800); } catch (e) {}
  }));

  // Track booking and gift card clicks (only fires where the pixels are loaded, i.e. the live site)
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (!a) return;
    const h = a.href;
    let ev = null;
    if (/booking\.omegabeautycincy\.com|zenoti\.com\/webstoreNew\/services/.test(h)) ev = 'BookNowClick';
    else if (/giftcards/.test(h)) ev = 'GiftCardClick';
    else if (h.startsWith('tel:')) ev = 'CallClick';
    if (!ev) return;
    if (window.fbq) window.fbq('trackCustom', ev, { page: location.pathname });
    if (window.ttq) window.ttq.track('ClickButton', { content_name: ev });
    if (window.gtag) window.gtag('event', ev, { page_path: location.pathname });
  });

  // Reveal sections on scroll
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.documentElement.classList.add('js');
    const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }), { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('main > section:not(:first-child) > .wrap').forEach(el => { el.classList.add('reveal'); io.observe(el); });
  }
})();
