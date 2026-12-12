import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
const source = await fs.readFile(new URL('../functions/index.js',import.meta.url),'utf8');
const {onRequest} = await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const manifest = {languages:['en','de','es','fr','it','pt','ja','zh','nl','ar','ko','hi']};
const cases = [
  ['de-DE,de;q=0.9,en;q=0.8','','de'],
  ['es-MX,es;q=0.9,en;q=0.8','','es'],
  ['fr-FR,fr;q=0.9','','fr'],
  ['it-IT','','it'],['pt-BR','','pt'],['ja-JP','','ja'],['zh-Hans-CN','','zh'],
  ['ko-KR,en;q=0.8','','ko'],['nl-NL','','nl'],['ar-SA','','ar'],['hi-IN','','hi'],['ru-RU,fr;q=0.8','','fr'],['ru-RU','','en'],['ar-SA','jms_lang=en','en'],
  ['ja;q=0.3,de;q=0.9','','de'],['de;q=0,en;q=0.7','','en'],
  ['ja-JP','jms_lang=en','en'],['fr-FR','jms_lang=de; foo=bar','de'],
  ['','','en'],
];
for(const [accept,cookie,lang] of cases){
 const response=await onRequest({request:new Request('https://jmsdesign.de/?test=1',{headers:{'Accept-Language':accept,Cookie:cookie}}),env:{ASSETS:{fetch:async()=>Response.json(manifest)}},next:()=>{throw new Error('unexpected next')}});
 assert.equal(response.status,302);
 assert.equal(response.headers.get('Location'),'https://jmsdesign.de/'+lang+'/?test=1');
 assert.match(response.headers.get('Cache-Control'),/no-store/);
 console.log('Language routing:',accept,cookie,'=>',lang);
}
const r=await onRequest({request:new Request('https://jmsdesign.de/',{headers:{'Accept-Language':'ja-JP'}}),env:{ASSETS:{fetch:async()=>new Response(null,{status:404})}},next:()=>{}});
assert.equal(r.headers.get('Location'),'https://jmsdesign.de/en/');
console.log('Language routing and missing-manifest fallback passed.');
