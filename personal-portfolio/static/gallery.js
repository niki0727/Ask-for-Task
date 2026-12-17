const viewer = document.querySelector('.viewer');
const fullPhoto = viewer.querySelector('img');
const count = viewer.querySelector('[data-count]');
const share = viewer.querySelector('[data-share]');
const previous = viewer.querySelector('[data-prev]');
const next = viewer.querySelector('[data-next]');
const links = [...document.querySelectorAll('a[data-frame]')];
let group;
let frames;
let index;
let opener;
let previousHash;
let fromHistory = false;
let resetShare;

function displayFrame(link, clicked = false) {
  const section = link.closest('[data-gallery]');
  if (section !== group) {
    group = section;
    if (section.matches('details')) {
      const project = section.dataset.project;
      viewer.querySelector('.viewer-bar a').href = project ? '/contact/?reference=' + encodeURIComponent(project) : '/contact/';
    }
    frames = [...group.querySelectorAll('a[data-frame]')];
  }
  index = frames.indexOf(link);
  fullPhoto.alt = link.querySelector('img').alt;
  fullPhoto.src = link.href;
  count.textContent = (index + 1) + ' / ' + frames.length;
  share.textContent = 'Copy link';
  clearTimeout(resetShare);
  previous.disabled = index === 0;
  next.disabled = index === frames.length - 1;
  if (!viewer.open) {
    opener = link;
    previousHash = location.hash.startsWith('#photo=') ? '' : location.hash;
    if (clicked) history.pushState({portfolioPhoto:true}, '', '#photo=' + link.dataset.frame);
    viewer.showModal();
    viewer.querySelector('[data-close]').focus();
  }
  history.replaceState(history.state, '', '#photo=' + link.dataset.frame);
}
function visitHash() {
  const hash = location.hash.slice(1);
  if (hash.startsWith('photo=')) {
    const link = links.find(item => item.dataset.frame === hash.slice(6));
    if (link) {
      const details = link.closest('details');
      if (details) details.open = true;
      displayFrame(link);
    }
  } else {
    if (viewer.open) {
      fromHistory = true;
      viewer.close();
      return;
    }
    const story = document.getElementById(hash);
    if (story?.matches('details')) {
      story.open = true;
      story.scrollIntoView();
    }
  }
}
function step(direction) {
  const destination = frames[index + direction];
  if (destination) displayFrame(destination);
}
if (typeof viewer.showModal === 'function') {
  for (const link of links) {
    link.addEventListener('click', event => {
      if (event.metaKey || event.shiftKey || event.ctrlKey || event.altKey) return;
      event.preventDefault();
      displayFrame(link, true);
    });
  }
  previous.onclick = () => step(-1);
  next.onclick = () => step(1);
  viewer.querySelector('[data-close]').onclick = () => viewer.close();
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') step(-1);
    if (event.key === 'ArrowRight') step(1);
  });
  let origin;
  fullPhoto.addEventListener('touchstart', event => {
    origin = event.touches.length === 1 ? event.touches[0] : null;
  }, {passive:true});
  fullPhoto.addEventListener('touchend', event => {
    if (!origin || window.visualViewport?.scale > 1) return;
    const dx = event.changedTouches[0].clientX - origin.clientX;
    const dy = event.changedTouches[0].clientY - origin.clientY;
    if (Math.abs(dx) > Math.max(50, Math.abs(dy) * 1.5)) step(dx < 0 ? 1 : -1);
    origin = null;
  }, {passive:true});
  share.onclick = async () => {
    try {
      await navigator.clipboard.writeText(location.href);
      share.textContent = 'Copied';
    } catch {
      window.prompt('Copy this photo link', location.href);
    }
    clearTimeout(resetShare);
    resetShare = setTimeout(() => { share.textContent = 'Copy link'; }, 2200);
  };
  viewer.addEventListener('close', () => {
    if (!fromHistory) {
      if (history.state?.portfolioPhoto) history.back();
      else history.replaceState(history.state, '', location.pathname + location.search + previousHash);
    }
    fromHistory = false;
    opener?.focus();
  });
  fullPhoto.addEventListener('error', () => { count.textContent = 'Image unavailable'; });
  window.addEventListener('hashchange', visitHash);
  visitHash();
}
