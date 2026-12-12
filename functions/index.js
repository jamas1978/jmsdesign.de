const BASE = ["en","de"];
function choose(accept, supported, cookie) {
  const match = cookie.match(/(?:^|;\s*)jms_lang=(en|de)(?:;|$)/);
  if (match) return match[1];
  const ranked = accept.split(",").map((part,i)=>{
    const [range,...params]=part.trim().split(";");
    const quality=params.find(x=>/^\s*q=/i.test(x));
    const q=quality?Number(quality.split("=")[1]):1;
    return {lang:range.toLowerCase().split("-")[0],q,i};
  }).filter(x=>x.q>0&&x.q<=1).sort((a,b)=>b.q-a.q||a.i-b.i);
  return ranked.find(x=>supported.includes(x.lang))?.lang || "en";
}
export async function onRequest({request,env,next}) {
  if (!["GET","HEAD"].includes(request.method)) return next();
  const url = new URL(request.url);
  let supported = BASE;
  try {
    const response=await env.ASSETS.fetch(new Request(new URL("/i18n-ready.json",url)));
    if(response.ok) {
      const manifest=await response.json();
      if(Array.isArray(manifest.languages)) supported=[...BASE,...manifest.languages.filter(x=>["es","fr","it","pt","ja","zh","nl","ar","ko","hi"].includes(x))];
    }
  } catch {}
  const lang=choose(request.headers.get("Accept-Language")||"",supported,request.headers.get("Cookie")||"");
  url.pathname="/"+lang+"/";
  return new Response(null,{status:302,headers:{Location:url.toString(),"Cache-Control":"private, no-store",Vary:"Accept-Language, Cookie"}});
}
