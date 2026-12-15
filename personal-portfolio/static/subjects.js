(() => {
  const menu = document.querySelector('.subjects');
  const choices = [...menu.querySelectorAll('a')];
  const cards = [...document.querySelectorAll('[data-subjects]')];
  const status = document.getElementById('result-count');

  function update() {
    const requested = new URLSearchParams(location.search).get('subject');
    const active = choices.find(link => link.dataset.subject === requested) || choices[0];
    const filter = active.dataset.subject;
    for (const link of choices) {
      if (link === active) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    let count = 0;
    for (const card of cards) {
      card.hidden = Boolean(filter && !card.dataset.subjects.split(' ').includes(filter));
      if (!card.hidden) count++;
    }
    status.textContent = active.textContent + ', ' + count + (count === 1 ? ' story' : ' stories');
  }

  for (const link of choices) {
    link.addEventListener('click', event => {
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (link.href !== location.href) history.pushState(null, '', link.href);
      update();
    });
  }
  window.addEventListener('popstate', update);
  window.addEventListener('pageshow', update);
  update();
  menu.hidden = false;
})();
