(() => {
  const title=document.getElementById('approach-title');
  if(!title || !('IntersectionObserver' in window)) return;
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
  if(reduced.matches) return;
  const words=[...title.querySelectorAll('.approach-complex')];
  const cells=[];
  for(const word of words){
    const final=word.querySelector('.approach-final');
    const layer=word.querySelector('.approach-letter-layer');
    [...final.textContent].forEach((ch,i)=>{
      const cell=document.createElement('span');
      cell.className='approach-letter';
      const flap=document.createElement('span');
      flap.className='approach-flap';
      flap.textContent=ch;
      cell.append(flap);layer.append(cell);
      cells.push({word,final,cell,flap,ch,i});
    });
  }
  // Measure the actual proportional type, so the final word never reflows.
  function measure(){
    for(const c of cells){
      const range=document.createRange();
      range.setStart(c.final.firstChild,c.i);range.setEnd(c.final.firstChild,c.i+1);
      const r=range.getBoundingClientRect(), w=c.word.getBoundingClientRect();
      c.cell.style.left=(r.left-w.left)+'px';
      c.cell.style.width=Math.max(1,r.width)+'px';
    }
  }
  let frame=0, startedAt=null, observer;
  const alphabet='abcdefghijklmnopqrstuvwxyz';
  const narrow='iljtf';const wide='mwobdgq';
  const finish=1800, answerAt=2030;
  function glyph(c,n,step){
    if(c.ch===',') return ['.',':',','][Math.abs(n*3+step*7)%3];
    let pool=narrow.includes(c.ch.toLowerCase())?narrow:wide.includes(c.ch.toLowerCase())?wide:alphabet;
    const ch=pool[(n*11+step*7)%pool.length];
    return c.ch===c.ch.toUpperCase()?ch.toUpperCase():ch;
  }
  function updateLetters(elapsed){
    cells.forEach((c,n)=>{
      const lock=700+Math.round(n/Math.max(1,cells.length-1)*1100);
      if(elapsed>=lock){c.flap.textContent=c.ch;c.flap.style.transform='none';return}
      const step=Math.floor(elapsed/110), phase=(elapsed%110)/110;
      const next=glyph(c,n,step+(phase>=.5?1:0));
      if(c.flap.textContent!==next)c.flap.textContent=next;
      const angle=phase<.5?-phase*150:(1-phase)*150;
      c.flap.style.transform='rotateX('+angle.toFixed(1)+'deg)';
    });
  }
  function render(now){
    frame=0;
    if(reduced.matches || startedAt===null) return;
    const elapsed=now-startedAt;
    if(elapsed<finish)updateLetters(elapsed);
    else title.classList.add('approach-resolved');
    if(elapsed>=answerAt)title.classList.add('approach-answered');
    if(elapsed<answerAt) frame=requestAnimationFrame(render);
  }
  const schedule=()=>{if(!frame&&startedAt!==null)frame=requestAnimationFrame(render)};
  measure();updateLetters(0);title.classList.add('approach-ready');
  observer=new IntersectionObserver(entries=>{
    if(!entries.some(entry=>entry.isIntersecting))return;
    if(reduced.matches){title.classList.remove('approach-ready');observer.disconnect();return}
    measure();startedAt=performance.now();observer.disconnect();schedule();
  },{threshold:.18});
  observer.observe(title);
  window.addEventListener('resize',()=>{if(!title.classList.contains('approach-resolved'))measure()},{passive:true});
  if(document.fonts)document.fonts.ready.then(()=>{if(!title.classList.contains('approach-resolved'))measure()});
  if(reduced.addEventListener)reduced.addEventListener('change',()=>{
    if(reduced.matches){observer.disconnect();title.classList.remove('approach-ready','approach-resolved','approach-answered');startedAt=null}
  });
})();
