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
  const lang=(document.documentElement.lang||'en').toLowerCase().split('-')[0];
  const kanaH='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ';
  const kanaK='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ';
  const kanji='課題複雑明快発想創造構成情報思考理解表現設計方向価値意味視点方法選択言葉伝達仕事目標変化';
  const han='挑战复杂创意清晰思想构成信息理解表达设计方向价值意义视角方法选择语言传达目标变化品牌沟通';

  const narrow='iljtf';const wide='mwobdgq';
  const finish=1800, answerAt=2030;
  function glyph(c,n,step){
    if(lang==='ko'){
      if(!/[\uAC00-\uD7A3]/u.test(c.ch))return c.ch;
      const pool='가나다라마바사아자차카타파하과제복잡명확생각창의표현브랜드디자인이해소통변화방향';
      return pool[(n*11+step*7)%pool.length];
    }
    if(lang==='ja'||lang==='zh'){
      if(/^[\s、。，！？：；・「」『』（）]$/u.test(c.ch)) return c.ch;
      const pool=lang==='zh'?han:/[\u3040-\u309f]/u.test(c.ch)?kanaH:/[\u30a0-\u30ff]/u.test(c.ch)?kanaK:kanji;
      return pool[(n*11+step*7)%pool.length];
    }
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
