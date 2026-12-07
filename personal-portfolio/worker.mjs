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

function measure(request, response, path, metrics, ctx) {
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
  const query = metrics.prepare(`
    INSERT INTO nikita_portfolio_daily_metrics (day, event, path, referral, device, total)
    VALUES (date('now'), ?, ?, ?, ?, 1)
    ON CONFLICT (day, event, path, referral, device) DO UPDATE SET total = total + 1
  `);
  ctx.waitUntil(query.bind(event, safePath, referralGroup(request), device).run().catch(() => {
    console.warn('Portfolio metric unavailable');
  }));
}

export default {
  async scheduled(_event, env) {
    await env.METRICS.prepare("DELETE FROM nikita_portfolio_daily_metrics WHERE day < date('now', '-90 days')").run();
  },
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.hostname === 'www.' + DOMAIN || (url.hostname === DOMAIN && url.protocol === 'http:')) {
      url.hostname = DOMAIN;
      url.protocol = 'https:';
      return Response.redirect(url.href, ['GET','HEAD'].includes(request.method) ? 301 : 308);
    }
    const contactRoute = url.pathname === '/api/enquiry' || url.pathname === '/out/instagram';
    const response = contactRoute ? await handleContact(request, env) : await env.ASSETS.fetch(request);
    measure(request, response, url.pathname, env.METRICS, ctx);
    return response;
  }
};
