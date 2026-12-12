const header = document.querySelector('[data-header]');

const year = document.getElementById('year');
if (year) year.textContent = new Date().getFullYear();

if (header) {
  const syncHeader = () => header.classList.toggle('scrolled', window.scrollY > 24);
  syncHeader();
  window.addEventListener('scroll', syncHeader, { passive: true });
}

// Static portfolio baseline: content is visible without scroll-triggered effects.

// Mobile navigation
(() => {
  const toggle = document.querySelector('.mobile-menu-toggle');
  const menu = document.querySelector('.mobile-menu-panel');
  if (!toggle || !menu) return;

  const closeMenu = () => {
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-label', toggle.dataset.labelOpen || 'Open navigation');
    menu.hidden = true;
    document.body.classList.remove('mobile-menu-open');
  };

  const positionMenu = () => {
    const pageHeader = document.querySelector('.site-header');
    const headerBottom = pageHeader ? pageHeader.getBoundingClientRect().bottom : 84;
    menu.style.top = `${Math.max(12, headerBottom + 10)}px`;
  };

  const openMenu = () => {
    positionMenu();
    toggle.setAttribute('aria-expanded', 'true');
    toggle.setAttribute('aria-label', toggle.dataset.labelClose || 'Close navigation');
    menu.hidden = false;
    document.body.classList.add('mobile-menu-open');
  };

  toggle.addEventListener('click', () => {
    toggle.getAttribute('aria-expanded') === 'true' ? closeMenu() : openMenu();
  });

  menu.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', closeMenu);
  });

  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
      closeMenu();
      toggle.focus();
    }
  });

  window.addEventListener('resize', () => {
    if (window.matchMedia('(min-width: 1001px)').matches) {
      closeMenu();
    } else if (toggle.getAttribute('aria-expanded') === 'true') {
      positionMenu();
    }
  });
})();

/* Keep project gallery captions on the rendered artwork, not its layout slot. */
(() => {
  const items = [...document.querySelectorAll('.project-gallery .gallery-card')]
    .map(card => ({ card, image: card.querySelector('img'), caption: card.querySelector('figcaption') }))
    .filter(({ image, caption }) => image && caption);
  if (!items.length) return;

  const px = value => parseFloat(value) || 0;
  let frame = 0;
  function positionCaptions() {
    frame = 0;
    for (const { card, image, caption } of items) {
      const box = card.getBoundingClientRect();
      const rect = image.getBoundingClientRect();
      const style = getComputedStyle(image);
      const left = rect.left + px(style.borderLeftWidth) + px(style.paddingLeft);
      const top = rect.top + px(style.borderTopWidth) + px(style.paddingTop);
      const width = rect.right - px(style.borderRightWidth) - px(style.paddingRight) - left;
      const height = rect.bottom - px(style.borderBottomWidth) - px(style.paddingBottom) - top;
      if (width <= 0 || height <= 0 || !box.width || !box.height) continue;

      const naturalWidth = image.naturalWidth || Number(image.getAttribute('width'));
      const naturalHeight = image.naturalHeight || Number(image.getAttribute('height'));
      let drawnWidth = width, drawnHeight = height;
      if (naturalWidth > 0 && naturalHeight > 0 &&
          ['contain', 'scale-down', 'none'].includes(style.objectFit)) {
        const fit = Math.min(width / naturalWidth, height / naturalHeight);
        const scale = style.objectFit === 'none' ? 1 :
          style.objectFit === 'scale-down' ? Math.min(1, fit) : fit;
        drawnWidth = naturalWidth * scale;
        drawnHeight = naturalHeight * scale;
      }

      // Gallery artwork uses centered object positioning. Clip to the image and figure.
      const drawnLeft = left + (width - drawnWidth) / 2;
      const drawnTop = top + (height - drawnHeight) / 2;
      const visibleLeft = Math.max(box.left, left, drawnLeft);
      const visibleRight = Math.min(box.right, left + width, drawnLeft + drawnWidth);
      const visibleTop = Math.max(box.top, top, drawnTop);
      const visibleBottom = Math.min(box.bottom, top + height, drawnTop + drawnHeight);
      const visibleWidth = visibleRight - visibleLeft;
      const visibleHeight = visibleBottom - visibleTop;
      if (visibleWidth <= 0 || visibleHeight <= 0) continue;
      const inset = Math.min(12, visibleWidth * .04, visibleHeight * .05);

      caption.style.setProperty('--caption-left', (visibleLeft - box.left + inset) + 'px');
      caption.style.setProperty('--caption-bottom', (box.bottom - visibleBottom + inset) + 'px');
      caption.style.setProperty('--caption-width', Math.max(0, visibleWidth - 2 * inset) + 'px');
    }
  }

  const schedule = () => {
    if (!frame) frame = requestAnimationFrame(positionCaptions);
  };
  if ('ResizeObserver' in window) {
    const observer = new ResizeObserver(schedule);
    for (const { card, image } of items) {
      observer.observe(card);
      observer.observe(image);
    }
  }
  for (const { image } of items) image.addEventListener('load', schedule);
  window.addEventListener('resize', schedule, { passive: true });
  window.addEventListener('pageshow', schedule);
  positionCaptions();
})();


// Remember an explicit language choice; the automatic root redirect uses it.
document.addEventListener("click", (event) => {
  const link=event.target.closest?.(".language-switch a[hreflang]");
  const lang=link?.getAttribute("hreflang");
  if(lang==="en"||lang==="de") document.cookie="jms_lang="+lang+"; Path=/; Max-Age=31536000; SameSite=Lax; Secure";
});
