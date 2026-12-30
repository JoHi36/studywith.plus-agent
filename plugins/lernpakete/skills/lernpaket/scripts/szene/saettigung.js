let probeX=0;
function mass(){
 const w=min(W,490);
 return [(W-w)/2,w]
}
const xs=x=>dec(x,cfg.schritt<1?1:0)+' '+cfg.einheit;
const stelle=x=>clamp(round(x/cfg.schritt),0,cfg.werte[0].length-1);
function init(){
 knob('x',{format:xs});
 interact(()=>true,(x,y,p)=>{
  const [offset,w]=mass();
  adjust('x',((x-offset)/w*340-42)/279)
 },null,true)
}
function sync(){
 probeX=val('x');
 const j=stelle(probeX);
 el.setAttribute('aria-label',cfg.achse+' '+xs(probeX)+'. '+cfg.namen.map((n,i)=>n+' '+dec(cfg.werte[i][j],1)+' Prozent').join('. ')+'.'+(plus.open?' Lösung bei '+xs(result('x').expected)+'.':''))
}
function paint(){
 const [x0,w]=mass(),X=u=>x0+w*u/340;
 const h=(H-88*px)/142,Y=v=>42*px+(v-41)*h;
 const a=X(42),b=X(321),y0=Y(183),y1=Y(41),e=cfg.kurven.length===2;
 const c=[mix(azure,ink,light?.57:.12),mix(gold,ink,light?.55:.08)];
 const j=stelle(probeX),z=plus.open?stelle(result('x').expected):-1;
 function marke(i,x,y,r,farbe,rand=0){
  if(i)curve([[x,y-r*1.14],[x+r*1.14,y],[x,y+r*1.14],[x-r*1.14,y],[x,y-r*1.14]],rand?farbe:null,rand,rand?null:farbe);
  else ring(x,y,r,rand?farbe:null,rand,rand?null:farbe)
 }
 for(let v=0;v<=100;v+=25){
  const y=Y(183-1.42*v);
  line(a,y,b,y,alpha(ink,v===0?.55:v===50?.39:.18),1.25,v===50?[5,6]:[]);
  caption(v,a-8*px,y,quiet,15,'right',505,a-x0-9*px)
 }
 for(let v=0;v<=cfg.bis;v+=cfg.teilung){
  const x=X(42+279*v/cfg.bis);
  line(x,y1,x,y0,alpha(ink,.12),1);
  caption(v,x,y0+14*px,quiet,15,'center',515,33)
 }
 const xpos=x=>X(cfg.kurven[0][x][0]),lese=xpos(j);
 const dunkel=mix(black,ink,.1),licht=mix(white,ink,.08);
 const loesung=mix(good,ink,light?.55:.14);
 if(plus.open&&z!==j)line(xpos(z),y1-6,xpos(z),y0+2,loesung,2.1,[4,4]);
 line(lese,y1-6,lese,y0+3,alpha(ink,.81),1.7);
 cfg.kurven.forEach((punkte,i)=>{
  const k=c[i],p=punkte.map(([x,y])=>[X(x),Y(y)]),x=e?X(8+170*i):X(90),y=15*px;
  marke(i,x+5*px,y,5.2*px,k);
  caption(cfg.namen[i]+'  '+dec(cfg.werte[i][j],1)+' %',x+17*px,y,k,17,'left',675,w*.47-16*px);
  if(!i)curve([[a,y0],...p,[b,y0]],null,0,linear(0,y1,0,y0,[alpha(k,.16),alpha(k,0)]));
  curve(p,k,3.35,null,i?[7.5,4]:[]);
  if(plus.open&&j!==z)marke(i,...p[z],7.6,loesung,2.2);
  glow(...p[j],18,k,.32);
  marke(i,...p[j],7.8,light?licht:dunkel);
  marke(i,...p[j],5.9,k);
  if(e&&i&&abs(p[j][1]-Y(cfg.kurven[0][j][1]))<11)dot(...p[j],3,c[0])
 });
 let text=plus.open?'Lösung bei '+xs(result('x').expected):cfg.achse+' in '+cfg.einheit+' · zum Messen ziehen';
 if(plus.open&&cfg.richtung){
  const n=z+cfg.richtung;
  const i=cfg.pruefe.findIndex(([op,g],i)=>{
   const v=cfg.werte[i][n];
   return op==='gleich'?v!==g:op==='ab'?v<g:op==='bis'?v>g:op==='unter'?v>=g:v<=g
  });
  if(i>=0){
   const wert=cfg.werte[i][n];
   text=xs(result('x').expected)+' · bei '+dec(n*cfg.schritt,cfg.schritt<1?1:0)+' hat '+cfg.namen[i]+' '+dec(wert,Number.isInteger(wert)?0:1)+' %'
  }
 }
 caption(text,W/2,H-10*px,plus.open?loesung:ink,15,'center',plus.open?675:525,w*.97);
 return false
}
