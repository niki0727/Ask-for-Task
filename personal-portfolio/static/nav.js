const header = document.querySelector('.site-header');
const menu = header.querySelector('button');
const navigation = header.querySelector('nav');
const compact = matchMedia('(max-width: 700px)');

function setMenu(open) {
  navigation.hidden = compact.matches && !open;
  menu.hidden = !compact.matches;
  menu.textContent = open ? 'Close' : 'Menu';
  menu.setAttribute('aria-expanded', String(open));
  header.classList.toggle('expanded', open);
  if (open) navigation.querySelector('a').focus({ preventScroll: true });
}
setMenu(false);
compact.addEventListener('change', () => setMenu(false));
menu.addEventListener('click', () => setMenu(navigation.hidden));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && header.classList.contains('expanded')) {
    setMenu(false);
    menu.focus();
  }
});
document.addEventListener('click', event => {
  if (!header.contains(event.target) && header.classList.contains('expanded')) setMenu(false);
});
header.addEventListener('focusout', event => {
  if (event.relatedTarget && !header.contains(event.relatedTarget)) setMenu(false);
});
