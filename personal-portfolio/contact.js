(() => {
  const form = document.getElementById('enquiry-form');
  if (!form) return;
  const reference = form.elements.reference;
  const requested = new URLSearchParams(location.search).get('reference');
  if (requested && [...reference.options].some(option => option.value === requested)) {
    reference.value = requested;
    reference.selectedOptions[0].defaultSelected = true;
    reference.closest('label').hidden = false;
  }
  const example = document.querySelector('.contact-example');
  const cover = example.querySelector('img');
  const label = example.querySelector('span');
  const fallback = { path:example.href, src:cover.src, title:label.textContent };
  function showReference() {
    const option = reference.selectedOptions[0];
    example.href = option.value ? '/work/' + option.value + '/' : fallback.path;
    cover.src = option.dataset.cover || fallback.src;
    label.textContent = option.value ? option.textContent : fallback.title;
    example.classList.toggle('referenced', Boolean(option.value));
  }
  showReference();
  reference.addEventListener('change', showReference);
  window.addEventListener('pageshow', showReference);
  if (!window.crypto?.randomUUID || !window.fetch) return;
  const status = form.querySelector('[role=status]');
  const button = form.querySelector('button[type=submit]');
  const uncertain = 'Delivery could not be confirmed. Try again or email Nikita directly.';
  let previousBody;
  let key;
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (button.disabled) return;
    const body = new URLSearchParams(new FormData(form)).toString();
    if (body !== previousBody) {
      key = crypto.randomUUID();
      previousBody = body;
    }
    button.disabled = true;
    status.textContent = 'Sending your enquiry…';
    try {
      const response = await fetch(form.action, {
        method: 'POST',
        headers: { 'Accept': 'application/json', 'Content-Type': 'application/x-www-form-urlencoded', 'Idempotency-Key': key },
        body
      });
      const result = await response.json();
      status.textContent = result.message || uncertain;
      if (response.ok && result.ok) {
        form.reset();
        showReference();
        previousBody = undefined;
      }
    } catch {
      status.textContent = uncertain;
    } finally {
      button.disabled = false;
    }
  });
})();
