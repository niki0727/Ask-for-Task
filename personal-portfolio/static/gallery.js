const links = [...document.querySelectorAll('[data-view]')];
const viewer = document.querySelector('.viewer');

if (viewer && typeof viewer.showModal === 'function') {
  const frame = viewer.querySelector('[data-frame]');
  const count = viewer.querySelector('[data-count]');
  const close = viewer.querySelector('[data-close]');
  let current = 0;
  let opener;
  function show(index) {
    current = (index + links.length) % links.length;
    const link = links[current];
    frame.alt = link.querySelector('img').alt;
    frame.src = link.href;
    count.textContent = (current + 1) + ' / ' + links.length;
  }
  links.forEach((link, index) => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    opener = link;
    show(index);
    viewer.showModal();
    close.focus();
  }));
  viewer.querySelector('[data-prev]').addEventListener('click', () => show(current - 1));
  viewer.querySelector('[data-next]').addEventListener('click', () => show(current + 1));
  close.addEventListener('click', () => viewer.close());
  viewer.addEventListener('close', () => opener?.focus({ preventScroll: true }));
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      show(current + (event.key === 'ArrowLeft' ? -1 : 1));
    }
  });
}
