(() => {
  const form = document.getElementById('enquiry-form');
  if (!form) return;
  const reference = form.elements.reference;
  const requested = new URLSearchParams(location.search).get('reference');
  if (requested && [...reference.options].some(option => option.value === requested)) {
    reference.value = requested;
    reference.selectedOptions[0].defaultSelected = true;
  }
  const example = document.querySelector('.contact-example');
  const cover = example.querySelector('img');
  function showReference() {
    const option = reference.selectedOptions[0];
    example.hidden = !option.value;
    example.classList.toggle('referenced', Boolean(option.value));
    if (option.value) {
      example.href = '/work/' + option.value + '/';
      example.setAttribute('aria-label', 'View ' + option.textContent);
      cover.src = option.dataset.cover;
    } else {
      example.removeAttribute('href');
      example.removeAttribute('aria-label');
      cover.removeAttribute('src');
    }
  }
  showReference();
  reference.addEventListener('change', showReference);
  window.addEventListener('pageshow', showReference);
  if (!window.crypto?.randomUUID || !window.fetch) return;
  const status = form.querySelector('[role=status]');
  const button = form.querySelector('button[type=submit]');
  const uncertain = 'Delivery could not be confirmed. Try again or email Nikita directly.';
  const receipt = document.querySelector('.enquiry-receipt');
  function report(message) {
    status.textContent = message;
    status.focus({preventScroll: true});
    status.scrollIntoView({block: 'nearest'});
  }
  let previousBody;
  let key;
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (button.disabled || form.hidden) return;
    const body = new URLSearchParams(new FormData(form)).toString();
    if (body !== previousBody) {
      key = crypto.randomUUID();
      previousBody = body;
    }
    const email = form.elements.email.value.trim();
    const project = reference.value ? reference.selectedOptions[0].textContent : '';
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 25000);
    button.disabled = true;
    form.setAttribute('aria-busy', 'true');
    form.querySelectorAll('input, textarea, select').forEach(input => input.disabled = true);
    status.textContent = 'Sending your enquiry…';
    try {
      const response = await fetch(form.action, {
        method: 'POST',
        headers: { 'Accept': 'application/json', 'Content-Type': 'application/x-www-form-urlencoded', 'Idempotency-Key': key },
        body, signal: controller.signal
      });
      const result = await response.json();
      if (!response.ok || !result.ok) {
        report(result.message || uncertain);
        return;
      }
      receipt.querySelector('[data-result]').textContent = result.message;
      receipt.querySelector('[data-follow-up]').textContent = 'I’ll reply to ' + email + '.' +
        (project ? ' Your reference is ' + project + '.' : '');
      form.reset();
      form.hidden = true;
      const title = document.querySelector('.contact-intro h1');
      title.textContent = 'Enquiry sent';
      receipt.prepend(title);
      document.querySelector('.contact-intro').hidden = true;
      receipt.hidden = false;
      receipt.focus({preventScroll: true});
      window.scrollTo(0, 0);
    } catch {
      report(uncertain);
    } finally {
      clearTimeout(timer);
      form.removeAttribute('aria-busy');
      form.querySelectorAll('input, textarea, select').forEach(input => input.disabled = false);
      button.disabled = false;
    }
  });
})();
