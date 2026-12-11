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
