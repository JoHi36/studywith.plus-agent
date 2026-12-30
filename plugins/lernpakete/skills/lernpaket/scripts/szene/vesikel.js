// Vergrößerter Liposomquerschnitt. Zeit in Sekunden. Das Verhältnis der Radien dient der Sichtbarkeit.
function schaleV(u,v,r,t,h){
 if(![u,v,r,t].every(Number.isFinite)||r<=0||r>1e5||typeof h!=='boolean')throw new Error('Lipidblatt und Maße prüfen');
 const j=h?1:-1,n=h?42:25,a=h?r:.588*r;
 const base=h?turq:azure,ton=mix(h?gold:orange,ink,light?.26:.18);
 const kopf=[];
 for(let i=0;i<n;i++){
  const w=T*(i+.22)/n+j*.011*sin(t*1.1+i*.7),c=cos(w),s=sin(w);
  const x=a+.008*r*sin(t*1.6+i*1.74),d=clamp(.6-.26*s-.18*c);
  for(const z of [-1,1]){
   const teil=(k,l)=>[u+c*(x-j*r*k)-s*r*z*l,v+s*(x-j*r*k)+c*r*z*l];
   const p=[teil(.026,.015),teil(.071,.033),teil(.112,.027),teil(.166,.037+.009*sin(t+i+z*2)),teil(.204,.031+.012*cos(t*1.4-i))];
   curve(p,alpha(black,.56),r*.038);
   curve(p,alpha(ton,.53+.4*d),r*.023)
  }
  kopf.push([u+x*c,v+x*s,r*(.062+.006*d),d])
 }
 for(const [x,y,g,d]of kopf){
  ball(x,y,g,mix(base,white,round(d*5)*.043));dot(x-g*.3,y-g*.41,g*.16,alpha(white,.42))
 }
}
