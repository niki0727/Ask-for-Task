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
  // Keep the native scroll-snap book underneath the temporary paper surfaces.
  // Swipes, text alternatives and full-resolution links remain native.
  const stage = pages.parentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let motion;
  function face(spread, right) {
    const half = document.createElement('div');
    half.className = 'book-face';
    const images = spread.querySelectorAll('img');
    const original = images[right ? images.length - 1 : 0];
    const image = new Image();
    image.alt = '';
    image.src = original.currentSrc || original.src;
    if (images.length === 1) {
      image.className = 'wrap';
      if (right) image.style.transform = 'translateX(-50%)';
    }
    half.append(image);
    return half;
  }
  function turn(step) {
    const target = current + step;
    if (!spreads[target]) return;
    motion?.cancel();
    const before = spreads[current];
    const after = spreads[target];
    pages.scrollTo({left: after.offsetLeft - spreads[0].offsetLeft, behavior: 'instant'});
    sync();
    if (reduced.matches || !stage.animate ||
        [...after.querySelectorAll('img')].some(image => !image.naturalWidth)) return;

    const forward = step > 0;
    const layer = document.createElement('div');
    layer.className = 'book-layer';
    layer.setAttribute('aria-hidden', 'true');
    const fixed = face(before, !forward);
    const leaf = document.createElement('div');
    leaf.className = 'book-leaf';
    leaf.style.transformOrigin = forward ? 'left' : 'right';
    (forward ? leaf : fixed).style.left = '50%';
    const reverse = face(after, !forward);
    reverse.classList.add('reverse');
    leaf.append(face(before, forward), reverse);
    layer.append(fixed, leaf);
    stage.append(layer);
    motion = leaf.animate([{transform:'rotateY(0)'}, {transform:'rotateY(' + (-180 * step) + 'deg)'}],
      {duration: 460, easing: 'cubic-bezier(.36,.03,.24,1)', fill: 'forwards'});
    motion.onfinish = motion.oncancel = () => layer.remove();
  }
  pages.addEventListener('pointerdown', () => motion?.cancel());
  reduced.addEventListener('change', () => motion?.cancel());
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
