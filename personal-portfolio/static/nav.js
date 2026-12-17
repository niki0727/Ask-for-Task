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

// Return a client to the category they were comparing without carrying tracking parameters.
const workLink = document.querySelector('.story-intro .crumb');
if (workLink && document.referrer) {
  const previous = new URL(document.referrer);
  const subject = previous.searchParams.get('subject');
  if (previous.origin === location.origin && previous.pathname === '/work/' && subject) {
    workLink.href = '/work/?subject=' + encodeURIComponent(subject);
    workLink.textContent = '← Back to work';
  }
}
