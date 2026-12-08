(() => {
  const form = document.getElementById('enquiry-form');
  if (!form) return;
  const reference = form.elements.reference;
  const requested = new URLSearchParams(location.search).get('reference');
  if (requested && [...reference.options].some(option => option.value === requested)) {
    reference.value = requested;
    reference.closest('label').hidden = false;
  }
  if (!window.crypto?.randomUUID || !window.fetch) return;
  const status = form.querySelector('[role=status]');
  const button = form.querySelector('button[type=submit]');
  const uncertain = 'Delivery could not be confirmed. Try again or use the email link below.';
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
        previousBody = undefined;
      }
    } catch {
      status.textContent = uncertain;
    } finally {
      button.disabled = false;
    }
  });
})();
