let grenze,tp,tn,fp,fn;
const ort=x=>x*W/340;
const platz=n=>ort(18+(n-1)*cfg.schritt);
function init(){
 knob('schwelle',{format:n=>String(n)});
 interact((x,y)=>true,(x,y)=>adjust('schwelle',(340*x/W-18)/((cfg.anzahl-1)*cfg.schritt)),null,true)
}
function vergleich(){
 const n=result('schwelle').expected;
 let richtig=0,gesamt=0,erkannt=0,krank=0;
 for(const [x,y,g,j] of cfg.punkte){
  if(g){krank++;if(j>=n)erkannt++}
  else {gesamt++;if(j<n)richtig++}
 }
 const ab='Ab '+n+' · ';
 if(cfg.regel==='alle')return ab+erkannt+'/'+krank+' erkannt';
 if(cfg.regel==='folgen'){
  const f=krank-erkannt,p=gesamt-richtig;
  return ab+cfg.vorgabe+' × '+f+' + '+p+' = '+(f*cfg.vorgabe+p)
 }
 return ab+'Spezifität '+richtig+'/'+gesamt+' = '+dec(100*richtig/gesamt,(100*richtig)%gesamt?1:0)+' %'
}
function sync(){
 grenze=val('schwelle');
 tp=tn=fp=fn=0;
 for(const [x,y,g,j] of cfg.punkte){
  if(g){if(j>=grenze)tp++;else fn++}
  else {if(j>=grenze)fp++;else tn++}
 }
 el.setAttribute('aria-label',cfg.info+' Positiv ab Stufe '+grenze+'. Richtig positiv '+tp+', richtig negativ '+tn+', falsch positiv '+fp+', falsch negativ '+fn+'.'+(plus.open?' Ziel. '+vergleich()+'.':''))
}
function paint(){
 const cc=[mix(blue,ink,light?.46:.1),mix(orange,ink,light?.46:.12)];
 const c=mix(gold,ink,light?.56:.13),a=mix(good,ink,light?.55:.18);
 const platzY=n=>H*(.047+(n/166)*.446);
 const r=min(W*.018,H*.136/cfg.maximum);
 const mark=(x,y,j,ausgespart=false,rad=r)=>{
  const ton=cc[j],fuellung=ausgespart?null:ton;
  if(j)curve([[x,y-rad],[x+rad,y],[x,y+rad],[x-rad,y],[x,y-rad]],ton,1.3,fuellung);
  else ring(x,y,rad*.88,ton,1.3,fuellung)
 };
 for(let i=0;i<2;i++){
  mark(ort(14+i*170),H*.057,i,false,6.6);
  caption(cfg.gruppen[i],ort(95+i*170),H*.057,ink,16,'center',595,W*.39)
 }
 const gr=platz(grenze),base=platzY(166);
 ctx.fillStyle=linear(0,H*.13,0,base,[alpha(gold,.015),alpha(gold,.153)]);
 ctx.fillRect(gr,H*.119,platz(cfg.anzahl+1)-gr,base-H*.119);
 for(let i=1;i<=cfg.anzahl;i++){
  const x=platz(i+.5);
  caption(i+'',x,H*.554,i>=grenze?c:quiet,16,'center',610);
  line(platz(i),H*.135,platz(i),base,alpha(ink,.16),1,[3,4])
 }
 line(platz(1),base,platz(cfg.anzahl+1),base,alpha(ink,.65),1.3);
 for(const [u,v,g,j] of cfg.punkte)mark(ort(u),platzY(v),g,j<grenze);
 line(gr,H*.127,gr,base+6,c,2.4);ball(gr,H*.129,5.75,gold);
 for(let i=0;i<2;i++){
  const x=W*(.25+i*.5),anteil=i?tp/(tp+fn):tn/(tn+fp);
  caption(i?'Sensitivität':'Spezifität',x,H*.656,ink,15,'center',570,W*.46);
  caption(dec(100*anteil,Number.isInteger(anteil*100)?0:1)+' %',x,H*.75,cc[i],20,'center',670);
  caption((i?fn:fp)+(i?' verpasst':' Fehlalarm'+(fp===1?'':'e')),x,H*.842,quiet,14,'center',520,W*.46)
 }
 if(plus.open){
  const n=result('schwelle').expected,x=platz(n);
  line(x,H*.14,x,base,a,2.4,[4,4]);ring(x,H*.129,8.4,a,2.2);
  caption(vergleich(),W/2,H*.947,a,16,'center',645,W-6*px)
 }else if(cfg.regel==='folgen')caption('Belastung '+cfg.vorgabe+' × '+fn+' + '+fp+' = '+(fn*cfg.vorgabe+fp),W/2,H*.947,c,16,'center',645);
 else caption('Gefüllt = positiv getestet',W/2,H*.947,quiet,14);
 return false
}
