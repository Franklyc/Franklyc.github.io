'use strict';
// Density in the same 540-by-320 coordinates as the contours in density.svg.
function density(x,y) {
  const gaussian=(x0,y0,sx,sy,rho)=>{
    const a=(x-x0)/sx, b=(y-y0)/sy;
    return Math.exp(-(a*a+b*b-2*rho*a*b)/(2*(1-rho*rho)));
  };
  return gaussian(170,194,58,37,-.38)+.94*gaussian(355,115,52,37,-.48)+.39*gaussian(268,156,54,36,.48);
}
function walk(seed,scale,n=400) {
  const uniform=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)+.5)/4294967296;
  let x=118,y=198,accepted=0;
  const points=[[x,y]];
  for(let i=0;i<n;i++){
    const length=scale*Math.sqrt(-2*Math.log(uniform())), angle=2*Math.PI*uniform();
    const px=x+length*Math.cos(angle), py=y+length*Math.sin(angle);
    if(uniform()*density(x,y)<density(px,py)){
      x=px;y=py;accepted++;
    }
    points.push([x,y]);
  }
  return {points,accepted};
}
function draw(canvas,points,last=points.length-1) {
  const c=canvas.getContext('2d');
  const get=v=>getComputedStyle(document.documentElement).getPropertyValue('--'+v).trim();
  c.setTransform(2,0,0,2,0,0);c.clearRect(0,0,540,320);
  function dot(x,y,r,color,opacity=1){
    c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.globalAlpha=opacity;c.fillStyle=color;c.fill();
  }
  const pt=get('point'),trace=get('trace'),end=get('orange');
  c.strokeStyle=trace;c.beginPath();c.lineJoin='round';c.lineWidth=.94;c.globalAlpha=.32;
  for(let i=0;i<=last;i++)c.lineTo(...points[i]);
  c.stroke();
  for(let i=0;i<last;i++){
    if(points[i][0]!==points[i+1][0]) dot(...points[i],1.95,pt,.76);
  }
  const pos=points[last];
  c.beginPath();c.globalAlpha=1;c.strokeStyle=end;c.lineWidth=1.65;
  for(let i=Math.max(0,last-12);i<=last;i++) c.lineTo(...points[i]);
  c.stroke();
  for(let i=Math.max(0,last-12);i<last;i++)dot(...points[i],2.4,end);
  dot(...pos,12,end,.16);dot(...pos,7,'#ffffff');dot(...pos,5.4,end);
  c.globalAlpha=1;
}
function setup(){
  const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
  const root=document.documentElement,theme=$('#theme'), hero=$('.sampler canvas'), lab=$('#lab'), exp=$('#experiment');
  const replay=$('#replay'), range=$('#scale'), td=$('#text-dialog'), content=$('#export'), dl=$('#bib-link');
  const seed=15, chain=walk(seed,34).points, max=chain.length-1;
  let labSeed=seed, step=max, anim=0, start=0, emailTimer=0, textTimer=0;
  const motion=matchMedia('(prefers-reduced-motion: reduce)');
  function repaint(){
    const dark=root.dataset.mode==='dark';
    theme.setAttribute('aria-label','Switch to '+(dark?'light':'dark')+' mode');
    draw(hero,chain,step);
    if(lab.open)redrawLab();
  }
  repaint();
  theme.hidden=false;
  theme.onclick=()=>{
    root.dataset.mode=root.dataset.mode==='dark'?'light':'dark';
    try{localStorage.setItem('mode',root.dataset.mode)}catch(e){}
    repaint();
  };
  function finish(){
    cancelAnimationFrame(anim);anim=0;step=max;draw(hero,chain,step);
    $('#replay span').textContent='Replay';
  }
  function tick(t){
    if(!start)start=t;
    step=Math.min(max,Math.floor((t-start)/13));
    draw(hero,chain,step);
    if(step===max)finish();else anim=requestAnimationFrame(tick);
  }
  replay.hidden=false;
  replay.onclick=()=>{
    if(anim){finish();return}
    if(motion.matches){
      step=step===max?40:Math.min(max,step+40);draw(hero,chain,step);
      $('#replay span').textContent=step===max?'Replay':'Next 40';
      return;
    }
    start=0;$('#replay span').textContent='Finish';anim=requestAnimationFrame(tick);
  };
  function redrawLab(){
    const {points,accepted}=walk(labSeed,+range.value);
    const right=points.slice(1).filter(([x])=>x>=270).length;
    draw($('#lab canvas'),points);
    $('#scale-label').textContent=range.value;
    $('.readout').textContent=max+' steps · '+Math.round(100*accepted/max)+'% accepted · '+Math.round(right/max*100)+'% on the right half';
  }
  exp.hidden=false;exp.title='Explore how jump size affects sampling';
  exp.onclick=()=>{finish();labSeed=seed;range.value=34;lab.showModal();redrawLab()};
  range.oninput=redrawLab;
  $('#random').onclick=()=>{labSeed=Math.floor(Math.random()*4294967296);redrawLab()};
  const selected=$('#featured'),every=$('#all');
  function filter(showAll){
    selected.setAttribute('aria-pressed',String(!showAll));
    every.setAttribute('aria-pressed',String(showAll));
    all('.paper[data-extra]').forEach(e=>e.hidden=!showAll);
  }
  function reveal(){
    const item=document.getElementById(location.hash.slice(1));
    if(item?.matches('.paper[data-extra]')){
      filter(true);item.scrollIntoView({behavior:'instant'});
    }
  }
  $('.filters').hidden=false;selected.onclick=()=>filter(false);every.onclick=()=>filter(true);
  filter(false);reveal();window.addEventListener('hashchange',reveal);
  const nav=all('nav a[href^="#"]');
  function track(){
    let id='#about';
    for(const a of nav)if($(a.hash).getBoundingClientRect().top<145)id=a.hash;
    if(scrollY>0 && innerHeight+scrollY>=document.documentElement.scrollHeight-2)id='#projects';
    for(const a of nav)if(a.hash===id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');
  }
  addEventListener('scroll',track,{passive:true});track();
  function showText(title,txt,href){
    clearTimeout(textTimer);
    $('#text-dialog .primary').lastChild.textContent=' Copy';
    content.textContent=txt.trim();content.classList.toggle('prose',!href);
    $('#dialog-label').textContent=title;
    dl.hidden=!href;if(href)dl.href=href;
    td.showModal();content.scrollTop=0;
  }
  all('dialog').forEach(d=>{
    d.querySelector('.close').onclick=()=>d.close();
    d.addEventListener('click',e=>{
      const b=d.getBoundingClientRect();
      if(e.target===d&&(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom))d.close();
    });
  });
  all('.cite').forEach(a=>a.onclick=e=>{
    if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
    e.preventDefault();showText('BibTeX',a.closest('article').querySelector('template').content.textContent,a.getAttribute('href'));
  });
  $('#bio').hidden=false;
  $('#bio').onclick=()=>showText('Short bio',$('#bio-text').content.textContent);
  all('[data-copy]').forEach(b=>{
    b.hidden=false;
    b.onclick=async()=>{
      const email=b.dataset.copy==='email';
      const value=email?$('.email a').textContent:content.textContent;
      let ok=false;
      try{await navigator.clipboard.writeText(value);ok=true}
      catch(e){
        const r=document.createRange();
        r.selectNodeContents(email?$('.email a'):content);
        const s=getSelection();s.removeAllRanges();s.addRange(r);
        try{ok=document.execCommand('copy')}catch(e){}
        if(ok)s.removeAllRanges();
      }

      if(email){
        $('#notice').textContent=ok?'Email copied':'Select and copy the email address';
        clearTimeout(emailTimer);
        emailTimer=setTimeout(()=>$('#notice').textContent='',2200);
      }else{
        b.lastChild.textContent=ok?' Copied':' Select and copy the text';
        clearTimeout(textTimer);
        textTimer=setTimeout(()=>b.lastChild.textContent=' Copy',1800);
      }
    }
  });
}
if(typeof document!=='undefined')setup();
