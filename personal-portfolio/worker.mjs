import { handleContact } from './contact-worker.mjs';

const DOMAIN = 'nikitapiazenko.com';

function referralGroup(request) {
  const ref = request.headers.get('Referer');
  if (!ref) return 'direct';
  try {
    const host = new URL(ref).hostname;
    if (host === DOMAIN || host === 'www.' + DOMAIN) return 'internal';
    if (/(^|\.)askfortask\.co\.uk$/.test(host)) return 'studio';
    if (/(^|\.)(instagram\.com|facebook\.com|linkedin\.com|t\.co|tiktok\.com)$/.test(host)) return 'social';
    if (/(^|\.)(google\.[a-z.]+|bing\.com|duckduckgo\.com)$/.test(host)) return 'search';
  } catch { /* Referrer may be incomplete or omitted. */ }
  return 'other';
}

function measure(request, response, path, metrics) {
  if (!metrics || request.headers.get('DNT') === '1' || request.headers.get('Sec-GPC') === '1') return;
  let event;
  if (request.method === 'POST' && response.headers.get('X-Portfolio-Conversion') === 'enquiry') {
    event = 'enquiry';
  } else if (request.method === 'GET' && path === '/out/instagram' && response.status >= 300 && response.status < 400) {
    event = 'instagram';
  } else if (request.method === 'GET' && !path.startsWith('/api/') && response.status === 200 && response.headers.get('Content-Type')?.startsWith('text/html')) {
    event = 'view';
  } else {
    return;
  }
  const device = /Mobile|Android|iPhone|iPad/i.test(request.headers.get('User-Agent') || '') ? 'mobile' : 'desktop';
  // Paths must be known public routes. Never record request parameters, identity or contact fields.
  const safePath = /^\/(?:[a-z0-9-]+\/)*$/.test(path) && path.length < 128 ? path : '';
  try {
    metrics.writeDataPoint({ blobs: [event, safePath, referralGroup(request), device] });
  } catch { /* Analytics must never interrupt a visit or enquiry. */ }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === 'www.' + DOMAIN || (url.hostname === DOMAIN && url.protocol === 'http:')) {
      url.hostname = DOMAIN;
      url.protocol = 'https:';
      return Response.redirect(url.href, ['GET','HEAD'].includes(request.method) ? 301 : 308);
    }
    const contactRoute = url.pathname === '/api/enquiry' || url.pathname === '/out/instagram';
    const response = contactRoute ? await handleContact(request, env) : await env.ASSETS.fetch(request);
    measure(request, response, url.pathname, env.METRICS);
    return response;
  }
};
