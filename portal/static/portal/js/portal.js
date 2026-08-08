document.addEventListener('DOMContentLoaded', () => {
  const shell = document.querySelector('.portal-shell');
  const menuButton = document.querySelector('[data-menu-toggle]');
  const isDesktop = () => window.matchMedia('(min-width: 901px)').matches;
  const closeMenu = () => { shell.classList.remove('menu-open'); menuButton?.setAttribute('aria-expanded', 'false'); };
  menuButton?.addEventListener('click', () => {
    if (isDesktop()) {
      const collapsed = shell.classList.toggle('menu-collapsed');
      menuButton.setAttribute('aria-expanded', String(!collapsed));
    } else {
      const open = shell.classList.toggle('menu-open');
      menuButton.setAttribute('aria-expanded', String(open));
    }
  });
  document.querySelector('[data-menu-close]')?.addEventListener('click', closeMenu);
  const profileButton = document.querySelector('[data-profile-toggle]');
  const profileMenu = document.querySelector('.profile-menu');
  profileButton?.addEventListener('click', (event) => { event.stopPropagation(); const open = profileMenu.classList.toggle('open'); profileButton.setAttribute('aria-expanded', String(open)); });
  document.addEventListener('click', (event) => { if (!profileMenu?.contains(event.target)) { profileMenu?.classList.remove('open'); profileButton?.setAttribute('aria-expanded', 'false'); } });
  window.addEventListener('resize', () => { if (isDesktop()) closeMenu(); else shell.classList.remove('menu-collapsed'); });
  document.addEventListener('keydown', (event) => { if (event.key === 'Escape') { closeMenu(); profileMenu?.classList.remove('open'); profileButton?.setAttribute('aria-expanded', 'false'); } });
});
