import { test } from 'node:test';
import assert from 'node:assert/strict';
import { handleContact } from './contact-worker.mjs';

const origin = 'https://nikitapiazenko.com';
const fields = {name:'Test',email:'qa@example.com',message:'Portrait commission',reference:'liv-kirby',company:'Test project',budget:'GBP 600',location:'London',type:'Portrait or editorial',consent:'yes'};
const request = (values = fields, headers = {}) => new Request(origin + '/api/enquiry', {
  method:'POST', headers:{accept:'application/json','content-type':'application/x-www-form-urlencoded',origin,...headers},body:new URLSearchParams(values)
});

test('maps custom fields, consent and retry key into the existing delivery backend', async () => {
  const key = crypto.randomUUID();
  const env = {A4T_CONTACT:{async fetch(target, init) {
    assert.equal(target, 'https://askfortask.co.uk/api/contact');
    assert.equal(init.headers['Idempotency-Key'],key);
    const data = JSON.parse(init.body);
    assert.equal(data.consent,true);
    assert.match(data.message,/Portfolio reference: Liv Kirby — https:\/\/nikitapiazenko\.com\/work\/liv-kirby\//);
    assert.equal(data.email,fields.email);
    assert.match(data.message,/Approximate budget: GBP 600/);
    assert.match(data.topic,/Nikita Piazenko portfolio/);
    return Response.json({ok:true});
  }}};
  const response = await handleContact(request(fields, {'Idempotency-Key':key}),env);
  assert.equal(response.status,200);
  assert.equal(response.headers.get('X-Portfolio-Conversion'),'enquiry');
});
test('native submissions return readable status and retries do not duplicate conversion',async()=>{
  const result = await handleContact(request(fields,{accept:'text/html'}),{A4T_CONTACT:{fetch:async()=>Response.json({ok:true,duplicate:true})}});
  assert.equal(result.headers.get('X-Portfolio-Conversion'),null);
  assert.equal(result.status,303);
  const confirmation = await handleContact(new Request(new URL(result.headers.get('Location'), origin)),{});
  assert.match(await confirmation.text(),/Enquiry sent/);
});
test('rejects invalid origin and large submissions, and treats the honeypot as a non-conversion', async()=>{
  assert.equal((await handleContact(request(fields,{origin:'https://example.com'}),{})).status,403);
  assert.equal((await handleContact(request({...fields,message:'a'.repeat(50000)}),{})).status,413);
  const trap=await handleContact(request({...fields,website:'example.org'}),{});
  assert.equal(trap.status,200);
  assert.equal(trap.headers.get('X-Portfolio-Conversion'),null);
});
test('preserves rate-limit guidance and never confirms a failed email', async()=>{
  const limited=await handleContact(request(),{A4T_CONTACT:{fetch:async()=>Response.json({ok:false},{status:429,headers:{'retry-after':'90'}})}});
  assert.equal(limited.status,429);
  assert.equal(limited.headers.get('retry-after'),'90');
  const failed=await handleContact(request(),{A4T_CONTACT:{fetch:async()=>{throw Error()}}});
  assert.equal(failed.status,503);
  assert.equal((await failed.json()).ok,false);
});
test('routes Instagram clicks to the fixed public account', async()=>{
  const result=await handleContact(new Request(origin+'/out/instagram'),{});
  assert.equal(result.headers.get('Location'),'https://www.instagram.com/piazenko_nikita/');
});
