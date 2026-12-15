(() => {
  const section = document.getElementById('book');
  const pages = section.querySelector('.book-spreads');
  const spreads = [...pages.children];
  const controls = section.querySelector('.book-turn');
  const [back, forward] = controls.querySelectorAll('button');
  const label = controls.querySelector('span');
  let current = -1;
  function sync() {
    const index = Math.max(0, Math.min(spreads.length - 1, Math.round(pages.scrollLeft / pages.clientWidth)));
    if (current === index) return;
    current = index;
    label.textContent = spreads[current].dataset.label;
    back.disabled = current === 0;
    forward.disabled = current === spreads.length - 1;
  }
  function turn(step) {
    pages.scrollTo({ left: pages.clientWidth * (current + step), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
  }
  back.onclick = () => turn(-1);
  forward.onclick = () => turn(1);
  pages.addEventListener('keydown', event => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    turn(event.key === 'ArrowRight' ? 1 : -1);
  });
  pages.addEventListener('scroll', sync, {passive: true});
  window.addEventListener('resize', sync);
  controls.hidden = false;
  sync();
})();
