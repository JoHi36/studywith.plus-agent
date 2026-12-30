/* Nur für lokale, bereits geladene SWP-Prüfseiten. Misst vor jeder Eingabe. */
() => {
 const result={bereiche:0,ueberdeckt:[],ausserhalb:[],umbruch:[],ueberlauf:[]};
 const W=innerWidth, H=innerHeight;
 const visible=el=>{const r=el.getBoundingClientRect(),s=getComputedStyle(el);return r.width>2&&r.height>2&&s.display!=='none'&&s.visibility!=='hidden'&&s.opacity!=='0'};
 const control=document.querySelector('button.ds-rate.is-flip:not(.is-next)');
 if(!control||!visible(control))throw Error('Prüfen-Schaltfläche fehlt. Die Vorlage hat sich geändert.');
 const c=control.getBoundingClientRect(), claimed=new Set();
 const targets=document.querySelectorAll('[data-fragment-question=true],button.ds-choice,button.ds-gap.is-slot,div.ds-choice[role=button],button.ds-board-name,button.ds-thing,button.ds-point-field,button.ds-image,input.ds-gap-input,input.ds-input,textarea.ds-input,[role=slider],.ds-scale,.ds-amount.is-own,.ds-course-field,.ds-check,.ds-pile-side,.ds-pile-card:not(.is-under),iframe');
 if(document.documentElement.scrollWidth>W+1)result.ueberlauf.push('Seite');
 for(let el of targets){
  if(!visible(el)||claimed.has(el))continue;
  const r=el.getBoundingClientRect();
  const name=(el.innerText||el.ariaLabel||el.tagName).trim().replace(/\s+/g,' ').slice(0,38)
  const entry=[name,Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]
  if(!el.matches('[data-fragment-question=true]'))result.bereiche++;
  if(r.top<-.5||r.bottom>H+.5||r.left<-.5||r.right>W+.5)result.ausserhalb.push(entry);
  if(el.matches('button.ds-board-name,button.ds-pile-side,button.ds-thing.is-now,button.ds-choice,button.ds-image,button.ds-gap.is-slot')){
   const hit=document.elementFromPoint(r.left+r.width*.5,r.top+r.height*.5);
   if(!hit||!el.contains(hit))result.ueberdeckt.push([...entry,'Treffpunkt verdeckt']);
  }
  if(r.bottom>c.top-10&&r.top<c.bottom+10&&r.right>c.left-8&&r.left<c.right+8)result.ueberdeckt.push(entry);
  if(el.scrollWidth>el.clientWidth+1&&el.tagName!=='INPUT'&&!el.classList.contains('ds-thing'))result.ueberlauf.push(entry);
  const walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);
  for(let n=walker.nextNode();n;n=walker.nextNode()){
   if(!n.parentElement||!visible(n.parentElement)||n.parentElement.closest('kbd,svg,style,script,.ds-visually-hidden'))continue;
   for(const hit of n.data.matchAll(/[\p{L}\p{M}]{5,}/gu)){
    const range=document.createRange();range.setStart(n,hit.index);range.setEnd(n,hit.index+hit[0].length);
    const rects=[...range.getClientRects()].filter(a=>a.width>0&&a.height>0);
    if(rects.some(b=>b.left<r.left-1||b.right>r.right+1||b.top<r.top-1||b.bottom>r.bottom+1)&&!result.ueberlauf.includes(entry))result.ueberlauf.push(entry);
    if(rects.length>1&&Math.abs(rects[0].top-rects[rects.length-1].top)>3)result.umbruch.push(hit[0]);
   }
  }
  for(const z of el.querySelectorAll('*'))claimed.add(z);
 }
 return result
}
