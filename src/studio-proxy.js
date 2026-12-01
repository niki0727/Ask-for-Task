import {featuredCreators} from '../studio/creators.mjs';

const upstreamOrigin = 'https://studio.askfortask.co.uk';
const wait = milliseconds => new Promise(resolve => setTimeout(resolve, milliseconds));
const startupChallenge = response => response.headers.has('cf-mitigated') ||
 response.headers.get('x-render-routing')?.startsWith('hibernate');

export async function warmStudio(fetcher=fetch) {
 try {
  const response = await fetcher(upstreamOrigin + '/studio/api/directory', {
   headers:{Accept:'application/json'}, signal:AbortSignal.timeout(70000)
  });
  await response.body?.cancel();
 } catch {
  // Warming is best effort. The user's sign-in email has already been accepted.
 }
}

function unavailable(path, method) {
 const headers = {'Cache-Control':'no-store', 'Retry-After':'60'};
 if (method === 'GET' && path === '/studio/api/directory') {
  return Response.json(featuredCreators, {headers:{...headers, 'X-Studio-Directory':'featured'}});
 }
 const message = 'Studio is temporarily busy. Wait a minute and try again.';
 if (path.startsWith('/studio/api/')) return Response.json({error:message}, {status:503,headers});
 return new Response('<!doctype html><html lang="en"><meta name="viewport" content="width=device-width, initial-scale=1"><meta charset="utf-8"><title>Studio temporarily busy</title><main><h1>Studio is temporarily busy</h1><p>Wait a minute and try again.</p><p><a href="/studio/#directory">Back to Creator Studio</a> · <a href="/contact/">Contact A4T Studio</a></p></main></html>', {status:503,headers:{...headers,'Content-Type':'text/html; charset=utf-8'}});
}

// A fixed upstream and bounded bodies: this is not an arbitrary URL proxy.
export async function proxyStudio(request, readBody, fetcher=fetch, pause=wait) {
 const url=new URL(request.url);
 const writing=!['GET','HEAD'].includes(request.method);
 if(writing && (request.headers.get('origin')!==url.origin || request.headers.get('sec-fetch-site')==='cross-site')) {
  return Response.json({error:'Please submit from the A4T website.'},{status:403});
 }
 if (request.method === 'GET' && url.pathname === '/studio/api/session' &&
     !/(?:^|;\s*)studio_session=/.test(request.headers.get('cookie') || '')) {
  return Response.json({member:null,hosted:true,operator:false,liveAI:false}, {headers:{'Cache-Control':'no-store'}});
 }
 const headers=new Headers({Accept:request.headers.get('accept')||'*/*'});
 const cookies=(request.headers.get('cookie')||'').split(';').map(item=>item.trim()).filter(item=>/^studio_(?:session|verified)=/.test(item));
 if(cookies.length) headers.set('Cookie',cookies.join('; '));
 if(writing) headers.set('Origin',upstreamOrigin);
 if(request.headers.has('content-type')) headers.set('Content-Type',request.headers.get('content-type'));
 try {
  const body=writing && request.body ? await readBody(request,100000) : undefined;
  const target=upstreamOrigin+url.pathname+url.search;
  const init={method:request.method,headers,body,redirect:'manual',signal:AbortSignal.timeout(75000)};
  let response=await fetcher(target,init);
  if (!writing && startupChallenge(response)) {
   await response.body?.cancel();
   await pause(1250);
   response=await fetcher(target,{...init,signal:AbortSignal.timeout(70000)});
  }
  const json = response.headers.get('content-type')?.startsWith('application/json');
  const unexpectedResponse = url.pathname.startsWith('/studio/api/') && !json &&
    !(url.pathname.startsWith('/studio/api/avatar/') && response.ok && response.headers.get('content-type')?.startsWith('image/'));
  if (startupChallenge(response) ||
      (response.status >= 500 && !json) || unexpectedResponse) {
   await response.body?.cancel();
   return unavailable(url.pathname, request.method);
  }
  const resultHeaders=new Headers(response.headers);
  resultHeaders.set('Cache-Control','no-store');
  return new Response(response.body,{status:response.status,headers:resultHeaders});
 } catch(error) {
  if (error.status === 413) return Response.json({error:'That request is too large.'},{status:413,headers:{'Cache-Control':'no-store'}});
  return unavailable(url.pathname, request.method);
 }
}
