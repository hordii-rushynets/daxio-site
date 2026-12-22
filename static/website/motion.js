// Site motion. Without this file or with reduced motion every page shows its final state.
(() => {
  if (!matchMedia('(prefers-reduced-motion: no-preference)').matches) return;
  const seen = (els, opt, fn) => {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.unobserve(e.target); fn(e.target); } }), opt);
    els.forEach(el => io.observe(el));
  };
  const all = s => [...document.querySelectorAll(s)];

  // drawings play once when they come into view, and again when the mouse enters their block
  seen(all('.night, .sc, .ic, .car .pic'), { threshold: .45 }, el => el.classList.add('go'));
  all('.card, .promo, .night').forEach(el => el.addEventListener('pointerenter', e => {
    if (e.pointerType !== 'mouse') return;
    const list = el.getAnimations({ subtree: true }).filter(a => a.animationName);
    if (list.every(a => a.playState === 'finished')) list.forEach(a => { a.currentTime = 0; a.play(); });
  }));

  // cards below the fold rise in, neighbours one after another
  const below = all('main .card, main .promo, main .q, main .tbl-wrap').filter(el => el.getBoundingClientRect().top > innerHeight && !el.parentElement.closest('.card'));
  below.forEach(el => {
    el.classList.add('rise');
    el.style.transitionDelay = Math.min([...el.parentElement.children].indexOf(el), 4) * 70 + 'ms';
  });
  seen(below, { rootMargin: '0px 0px -8% 0px' }, el => {
    el.classList.add('in');
    setTimeout(() => { el.classList.remove('rise', 'in'); el.style.transitionDelay = ''; }, 1100);
  });

  // taximeter: "190 ₴" counts up once
  seen(all('.big0'), { threshold: .6 }, el => {
    const text = el.textContent, end = parseInt(text, 10), t0 = performance.now();
    if (!end) return;
    const tick = t => {
      const k = Math.min(1, (t - t0) / 900);
      el.textContent = k < 1 ? text.replace(end, Math.round(end * (1 - (1 - k) ** 3))) : text;
      if (k < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });

  // guides and blog: a location dot moves along the header line as you read
  const head = document.querySelector('.site-h');
  if (head && document.querySelector('.legal .night')) {
    const bar = document.createElement('div');
    bar.className = 'road-p';
    bar.setAttribute('aria-hidden', 'true');
    bar.innerHTML = '<i></i><b></b>';
    head.append(bar);
    let busy = false;
    const move = () => { busy = false; bar.style.setProperty('--p', Math.min(1, scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight)).toFixed(4)); };
    addEventListener('scroll', () => { if (!busy) { busy = true; requestAnimationFrame(move); } }, { passive: true });
    addEventListener('resize', move);
    move();
  }
})();
