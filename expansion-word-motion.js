/* Preserve joining scripts: animate whole shaped words, never isolated letters. */
(() => {
 const title=document.getElementById('approach-title');
 if(!title||!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 const first=[...title.querySelectorAll('.approach-complex')];
 const answer=[...title.querySelectorAll('.approach-clear')];
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const animations=[];
 function restore(){for(const a of animations)a.cancel();for(const el of [...first,...answer]){el.style.opacity='';el.style.transform='';}title.classList.add('approach-resolved','approach-answered')}
 for(const el of first)el.style.opacity='.32';
 for(const el of answer)el.style.opacity='0';
 const observer=new IntersectionObserver(entries=>{
   if(!entries.some(e=>e.isIntersecting))return;
   observer.disconnect();
   if(reduced.matches){restore();return}
   first.forEach((el,i)=>{
    const a=el.animate([{opacity:.32,transform:'rotateX(-65deg)'},{opacity:.6,transform:'rotateX(35deg)'},{opacity:1,transform:'rotateX(0deg)'}],{duration:850,delay:i*115,fill:'forwards',easing:'cubic-bezier(.22,.61,.36,1)'});animations.push(a);
   });
   const delay=850+Math.max(0,first.length-1)*115+120;
   answer.forEach((el,i)=>{
    const a=el.animate([{opacity:0,transform:'translateY(.12em)'},{opacity:1,transform:'translateY(0)'}],{duration:480,delay:delay+i*55,fill:'forwards',easing:'ease-out'});animations.push(a);
   });
   Promise.all(animations.map(a=>a.finished)).then(restore).catch(restore);
 },{threshold:.18});
 observer.observe(title);
 if(reduced.addEventListener)reduced.addEventListener('change',()=>{if(reduced.matches){observer.disconnect();restore()}});
})();
