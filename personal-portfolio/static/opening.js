const opening = document.querySelector('.opening');
const stage = opening.querySelector('.opening-images');
const panels = [stage.firstElementChild, ...Array.from(stage.querySelectorAll('template'), t => t.content.firstElementChild)];
const story = opening.querySelector('[data-story]');
const counter = opening.querySelector('[data-position]');
let requested = 0;
let visible = panels[0];
opening.querySelector('.slide-controls').hidden = false;

async function changeStory(step) {
  requested = (requested + step + panels.length) % panels.length;
  const panel = panels[requested];
  if (panel === visible) return;
  const image = panel.querySelector('img');
  image.loading = 'eager';
  if (!panel.isConnected) {
    panel.classList.add('waiting');
    panel.inert = true;
    stage.append(panel);
  }
  try {
    await image.decode();
  } catch {
    if (!image.naturalWidth) {
      if (panel === panels[requested]) requested = panels.indexOf(visible);
      return;
    }
  }
  if (panel !== panels[requested]) return;
  visible.classList.add('waiting');
  visible.inert = true;
  panel.classList.remove('waiting');
  panel.inert = false;
  visible = panel;
  story.setAttribute('href', panel.getAttribute('href'));
  story.firstChild.textContent = panel.dataset.title + ' ';
  counter.textContent = String(requested + 1).padStart(2, '0') + ' / ' + String(panels.length).padStart(2, '0');
}
opening.querySelector('[data-back]').onclick = () => changeStory(-1);
opening.querySelector('[data-forward]').onclick = () => changeStory(1);
opening.addEventListener('keydown', event => {
  if (event.key === 'ArrowLeft') changeStory(-1);
  if (event.key === 'ArrowRight') changeStory(1);
});
let start;
stage.addEventListener('touchstart', event => {
  start = event.touches.length === 1 ? event.touches[0] : null;
}, {passive:true});
stage.addEventListener('touchend', event => {
  if (!start || window.visualViewport?.scale > 1) return;
  const dx = event.changedTouches[0].clientX - start.clientX;
  const dy = event.changedTouches[0].clientY - start.clientY;
  if (Math.abs(dx) > Math.max(50, Math.abs(dy) * 1.5)) changeStory(dx < 0 ? 1 : -1);
  start = null;
}, {passive:true});
