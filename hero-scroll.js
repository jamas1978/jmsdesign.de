(() => {
  const title = document.querySelector('.hero-title');
  if (!title) return;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  let frame = 0, current = 0, previous = 0;
  const clamp = n => Math.max(0, Math.min(1, n));
  function render(now) {
    frame = 0;
    if (reduced.matches) {
      current = 0; previous = 0;
      title.style.removeProperty('--hero-scroll-progress');
      return;
    }
    const y = Math.max(0, window.scrollY);
    const rect = title.getBoundingClientRect();
    const range = Math.max(150, rect.bottom + y - (window.innerHeight * .15));
    const p = clamp((y - 24) / Math.max(1, range - 24));
    const target = 1.35 * p * p * (3 - 2 * p);
    const dt = previous ? Math.min(48, now - previous) : 16;
    previous = now;
    current += (target - current) * (1 - Math.exp(-dt / 85));
    if (Math.abs(target - current) < .001) current = target;
    title.style.setProperty('--hero-scroll-progress', current.toFixed(4));
    if (current !== target) frame = requestAnimationFrame(render);
    else previous = 0;
  }
  const schedule = () => { if (!frame) frame = requestAnimationFrame(render); };
  window.addEventListener('scroll', schedule, {passive:true});
  window.addEventListener('resize', schedule, {passive:true});
  window.addEventListener('pageshow', schedule);
  if (reduced.addEventListener) reduced.addEventListener('change', schedule);
  schedule();
})();

/* Trigger the archive headline once, when it reaches the viewport. */
(() => {
  const title = document.getElementById('archive-title');
  if (!title || !('IntersectionObserver' in window) ||
      window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const observer = new IntersectionObserver(entries => {
    if (!entries.some(entry => entry.isIntersecting)) return;
    title.classList.add('archive-motion-played');
    observer.disconnect();
  }, {threshold:.15});
  title.classList.add('archive-motion-ready');
  observer.observe(title);
})();

/* Reversible archive exit, independent of the entrance animation. */
(() => {
  const title = document.getElementById('archive-title');
  if (!title) return;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  let frame = 0, current = 0, previous = 0;
  const clamp = n => Math.max(0, Math.min(1, n));
  function render(now) {
    frame = 0;
    if (reduced.matches) {
      current = 0; previous = 0;
      title.style.removeProperty('--archive-scroll-progress');
      return;
    }
    const rect = title.getBoundingClientRect();
    const start = window.innerHeight * .42;
    const end = -rect.height * .25;
    const p = clamp((start - rect.top) / Math.max(1, start - end));
    const target = 1.6 * p * p * (3 - 2 * p);
    const dt = previous ? Math.min(48, now - previous) : 16;
    previous = now;
    current += (target - current) * (1 - Math.exp(-dt / 90));
    if (Math.abs(target - current) < .001) current = target;
    title.style.setProperty('--archive-scroll-progress', current.toFixed(4));
    if (current !== target) frame = requestAnimationFrame(render);
    else previous = 0;
  }
  const schedule = () => { if (!frame) frame = requestAnimationFrame(render); };
  window.addEventListener('scroll', schedule, {passive:true});
  window.addEventListener('resize', schedule, {passive:true});
  window.addEventListener('pageshow', schedule);
  if (reduced.addEventListener) reduced.addEventListener('change', schedule);
  schedule();
})();
