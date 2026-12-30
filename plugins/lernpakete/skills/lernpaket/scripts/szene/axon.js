// Klassische Hodgkin-Huxley-Faser (6,3 °C), ein Raumpunkt. Alle Spannungen innen gegen außen.
// Injektion ab t=1 ms für 1 ms. Die beiden relativen Leitwerte gelten ab Beginn des ersten Pulses.
// Einheiten mV, ms, µA/cm², µF/cm² und mS/cm². Unveränderte Raten, C=1, Ruhe bei rund -65 mV.
function axonlauf(na=100,kal=100,strom=16,abstand=0,zweit=0,dauer=9){
 const input=[na,kal,strom,abstand,zweit,dauer];
 if(input.some(a=>!Number.isFinite(a))||na<0||na>100||kal<10||kal>100||strom<0||strom>60||abstand<0||abstand>30||zweit<0||zweit>60||dauer<4||dauer>42||[abstand,dauer].some(a=>Math.abs(a*100-Math.round(a*100))>1e-6)||(zweit>0&&(abstand<1||abstand+2>dauer)))throw Error('Versuchsparameter außerhalb der Modellgrenzen.');
 const dt=.01,limit=Math.round(dauer/dt),t2=Math.round((1+abstand)/dt),r=[];
 const q=(z)=>Math.abs(z)<1e-6?1+z*.5+z*z/12:-z/Math.expm1(-z);
 const rate=(v,m,h,n,gin,gik,j,out)=>{
  const an=.1*q((v+55)/10),am=q((v+40)/10);
  const bn=.125*Math.exp(-(v+65)/80),bm=4*Math.exp(-(v+65)/18);
  const ah=.07*Math.exp(-(v+65)/20),bh=1/(1+Math.exp(-(v+35)/10));
  const iNa=gin*m*m*m*h*(v-50),iK=gik*n*n*n*n*(v+77);
  out[0]=j-iNa-iK-.3*(v+54.387);
  out[1]=am*(1-m)-bm*m;out[2]=ah*(1-h)-bh*h;out[3]=an*(1-n)-bn*n;
  out[4]=iNa;out[5]=iK
 };
 let v=-65,m=.05293249,h=.59612075,n=.31767691;
 let vmax=-1e3,spitze=0,auf=null,ab=null;
 const a=[],b=[],c=[],d=[];
 for(let i=0;i<=limit;i++){
  const t=i*dt,gn=i<100?120:1.2*na,gk=i<100?36:.36*kal,j=i>=100&&i<200?strom:i>=t2&&i<t2+100?zweit:0;
  rate(v,m,h,n,gn,gk,j,a);
  if(!Number.isFinite(v)||v < -120||v>100)throw Error('Keine gültige Spannungsfolge.');
  if(v>vmax){vmax=v;spitze=t}
  if(i){
   const vor=r[i-1].v;
   if(vor<0&&v>=0&&auf===null)auf=t-dt*v/(v-vor);
   if(vor>=0&&v<0&&ab===null)ab=t-dt*v/(v-vor)
  }
  r.push({t,v,m,h,n,ina:a[4],ik:a[5],j});
  if(i===limit)break;
  rate(v+dt*a[0]/2,m+dt*a[1]/2,h+dt*a[2]/2,n+dt*a[3]/2,gn,gk,j,b);
  rate(v+dt*b[0]/2,m+dt*b[1]/2,h+dt*b[2]/2,n+dt*b[3]/2,gn,gk,j,c);
  rate(v+dt*c[0],m+dt*c[1],h+dt*c[2],n+dt*c[3],gn,gk,j,d);
  const add=k=>dt*(a[k]+2*b[k]+2*c[k]+d[k])/6;
  v+=add(0);m+=add(1);h+=add(2);n+=add(3)
 }
 return {r,spitze,vmax,auf,ab,breite:ab===null||auf===null?null:ab-auf}
}
