import projects from './projects.json' with { type: 'json' };
const maxBytes = 48_000;
const success = 'Thank you. Your enquiry has been sent to Nikita’s studio.';
const unavailable = 'Delivery could not be confirmed. Please try again or email Nikita directly.';
const fallback = 'hello@nikitapiazenko.com';

function reply(request, code, message, retryAfter, delivered = false) {
  const headers = { 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' };
  if (delivered) headers['X-Portfolio-Conversion'] = 'enquiry';
  if (retryAfter) headers['Retry-After'] = retryAfter;
  if (request.headers.get('accept')?.includes('application/json')) {
    return Response.json({ ok: code === 200, message }, { status: code, headers });
  }
  if (code === 200 && request.method === 'POST') {
    return new Response(null, {status:303,headers:{...headers, Location:'/api/enquiry?sent=1'}});
  }
  // Response copy is fixed by the application. Escape upstream validation text, too.
  const safe = message.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
  const title = code === 200 ? 'Enquiry sent' : 'Please check your enquiry';
  return new Response(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${title} | Nikita Piazenko</title></head><body style="margin:clamp(2rem,8vw,7rem);font:1.15rem/1.6 system-ui;background:#f8f6f0;color:#242421"><main><p>Nikita Piazenko</p><h1>${title}</h1><p>${safe}</p><p><a href="/contact/">Back to contact</a> · <a href="mailto:${fallback}">Email Nikita</a></p></main></body></html>`, {status:code,headers:{...headers,'Content-Type':'text/html; charset=utf-8'}});
}

async function readForm(request) {
  if (!request.body) return new URLSearchParams();
  if (Number(request.headers.get('content-length')) > maxBytes) return null;
  const reader = request.body.getReader();
  const decoder = new TextDecoder();
  let length = 0;
  let body = '';
  for (;;) {
    const {value, done} = await reader.read();
    if (done) return new URLSearchParams(body + decoder.decode());
    length += value.byteLength;
    if (length > maxBytes) {
      await reader.cancel();
      return null;
    }
    body += decoder.decode(value, {stream:true});
  }
}

export async function handleContact(request, env) {
  const url = new URL(request.url);
  if (url.pathname === '/out/instagram') {
    if (!['GET', 'HEAD'].includes(request.method)) return new Response(null, {status:405,headers:{Allow:'GET, HEAD'}});
    return new Response(null, { status:302, headers: { Location:'https://www.instagram.com/piazenko_nikita/', 'Cache-Control':'no-store', 'Referrer-Policy':'no-referrer', 'X-Robots-Tag':'noindex' } });
  }
  if (url.pathname !== '/api/enquiry') return new Response(null, {status:404});
  if (request.method === 'GET' && url.searchParams.get('sent') === '1') return reply(request, 200, success);
  if (request.method !== 'POST') return new Response(null, {status:405,headers:{Allow:'POST'}});
  const origin = request.headers.get('origin');
  if (origin && origin !== url.origin) return reply(request, 403, 'Please submit the enquiry from the contact page.');
  if (request.headers.get('content-type')?.split(';')[0].trim().toLowerCase() !== 'application/x-www-form-urlencoded') {
    return reply(request, 415, 'Please use the project enquiry form.');
  }
  const fields = await readForm(request);
  if (!fields) return reply(request, 413, 'Your enquiry is too long. Please shorten the project description.');
  if (fields.get('website')) return reply(request, 200, success);
  const optional = [['company', 'Company or project', 160], ['location', 'Location', 160], ['budget', 'Approximate budget', 100]];
  const description = fields.get('message')?.trim() || '';
  if (!description || description.length > 3400) return reply(request, 400, 'Please describe the project in up to 3,400 characters.');
  const extra = [];
  const reference = projects.find(project => project.slug === fields.get('reference'));
  if (reference) extra.push(`Portfolio reference: ${reference.title} — https://nikitapiazenko.com/work/${reference.slug}/`);
  for (const [field, label, limit] of optional) {
    const value = fields.get(field)?.trim();
    if (value?.length > limit) return reply(request, 400, `Please shorten the ${label.toLowerCase()} field.`);
    if (value) extra.push(`${label}: ${value.replace(/[\r\n]+/g, ' ')}`);
  }
  const type = fields.get('type')?.trim() || 'Creative enquiry';
  if (type.length > 75 || /[\r\n]/.test(type)) return reply(request, 400, 'Please choose a valid project type.');
  const payload = {
    topic: `Nikita Piazenko portfolio · ${type}`,
    name: fields.get('name'), email: fields.get('email'), targetDate: fields.get('targetDate') || '',
    message: [description, ...extra].join('\n\n'), consent: fields.get('consent') === 'yes'
  };
  const headers = {'Content-Type':'application/json','Idempotency-Key':request.headers.get('Idempotency-Key') || crypto.randomUUID()};
  const ip = request.headers.get('CF-Connecting-IP');
  if (ip) headers['CF-Connecting-IP'] = ip;
  try {
    const response = await env.A4T_CONTACT.fetch('https://askfortask.co.uk/api/contact', {method:'POST',headers,body:JSON.stringify(payload)});
    const result = await response.json();
    if (response.ok && result.ok) return reply(request, 200, success, null, !result.duplicate);
    if (response.status === 429) return reply(request, 429, 'Please wait a few minutes before sending again.', response.headers.get('Retry-After'));
    if (response.status === 400) return reply(request, 400, result.error || 'Please check your contact details.');
  } catch {
    // A retry with the same submission key checks the existing record and provider delivery.
  }
  return reply(request, 503, unavailable);
}
