const dialog = document.querySelector('.ar-viewer');
const image = dialog.querySelector('img');
const previous = dialog.querySelector('[data-prev]');
const next = dialog.querySelector('[data-next]');
let frames = [];
let index = 0;
let trigger;

function showFrame(frame) {
  trigger = frame;
  frames = [...frame.closest('details').querySelectorAll('[data-frame]')];
  index = frames.indexOf(frame);
  image.alt = frame.querySelector('img').alt;
  image.src = frame.href;
  previous.disabled = index === 0;
  next.disabled = index === frames.length - 1;
  dialog.querySelector('[aria-live]').textContent = (index + 1) + ' / ' + frames.length;
  if (!dialog.open) dialog.showModal();
  history.replaceState(null, '', '#photo=' + frame.dataset.frame);
}
function visitHash() {
  const hash = location.hash.slice(1);
  if (hash.startsWith('photo=')) {
    const frame = [...document.querySelectorAll('[data-frame]')].find(item => item.dataset.frame === hash.slice(6));
    if (frame) { frame.closest('details').open = true; showFrame(frame); }
  } else {
    const story = document.getElementById(hash);
    if (story?.matches('details')) { story.open = true; story.scrollIntoView(); }
  }
}
document.querySelectorAll('[data-frame]').forEach(frame => frame.addEventListener('click', event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  showFrame(frame);
}));
previous.onclick = () => { if (index > 0) showFrame(frames[index - 1]); };
next.onclick = () => { if (index + 1 < frames.length) showFrame(frames[index + 1]); };
dialog.querySelector('[data-close]').onclick = () => dialog.close();
dialog.addEventListener('keydown', event => {
  if (event.key === 'ArrowLeft') previous.click();
  if (event.key === 'ArrowRight') next.click();
});
dialog.addEventListener('close', () => {
  history.replaceState(null, '', '#' + trigger.closest('details').id);
  trigger.focus();
});
window.addEventListener('hashchange', visitHash);
visitHash();
