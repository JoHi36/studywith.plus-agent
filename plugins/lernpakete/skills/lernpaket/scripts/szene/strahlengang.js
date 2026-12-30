// Brechung und Fresnel-Reflexion in verlustfreien, isotropen, nicht magnetischen Medien.
function snellO(n1,n2,einfallswinkel){
 if(![n1,n2,einfallswinkel].every(Number.isFinite)||n1<=0||n2<=0||einfallswinkel<0||einfallswinkel>=90)throw new RangeError('Ungültiger Einfall');
 if(Math.min(n1,n2)<1e-8||Math.max(n1,n2)>1e8)throw new RangeError('Zahlenbereich des Modells prüfen');
 if(n1===n2)return {grenze:null,alpha:einfallswinkel,beta:einfallswinkel,rs:0,rp:0,R:0,transmission:1,total:false};
 const a=einfallswinkel*Math.PI/180,u=Math.sin(a),v=Math.cos(a),q=n1*u/n2;
 const grenze=n1>n2?Math.asin(n2/n1)*180/Math.PI:null;
 if(q>1+1e-13)return {grenze,alpha:einfallswinkel,beta:null,rs:1,rp:1,R:1,transmission:0,total:true};
 const b=Math.asin(Math.min(1,q)),t=Math.cos(b);
 const rs=((n1*v-n2*t)/(n1*v+n2*t))**2;
 const rp=((n2*v-n1*t)/(n2*v+n1*t))**2,R=(rs+rp)/2;
 return {grenze,alpha:einfallswinkel,beta:b*180/Math.PI,rs,rp,R,transmission:1-R,total:false}
}


// Paraxiale Abbildung in Luft. g positiv für den realen Gegenstand, f vorzeichenbehaftet.
function gaussL(f,g){
 if(!Number.isFinite(f)||!Number.isFinite(g)||g<=0||f===0)throw new RangeError('Endliche Brennweite und positiver Gegenstandsabstand erforderlich.');
 if(f===g)return {f,g,unendlich:true,b:null,m:null,reell:false};
 const b=f*g/(g-f);
 if(!Number.isFinite(b)||!Number.isFinite(b/g)||b===0||b/g===0)throw new RangeError('Maßstab und Längeneinheit prüfen');
 return {f,g,b,m:-b/g,reell:b>0,unendlich:false}
}


// Paraxiale Bildlage in einem Hauptschnitt. Dioptrien, Millimeter und Mikrometer.
function augenMeridian(brechwert,einfall,ziel,pupille,n=4/3){
 if(![brechwert,einfall,ziel,pupille,n].every(Number.isFinite)||brechwert+einfall<=0||ziel<=0||pupille<=0||n<=0)throw new RangeError('Ungültiges Modellauge');
 const wirksam=brechwert+einfall,fehler=wirksam-ziel;
 if(![wirksam,fehler,1000*n/wirksam,1000*n/ziel,1000*pupille*Math.abs(fehler)/ziel].every(Number.isFinite))throw new RangeError('Einheiten und Wertebereich prüfen');
 return {brechwert,wirksam,fehler,fokus:1000*n/wirksam,retina:1000*n/ziel,fleck:1000*pupille*Math.abs(fehler)/ziel}
}

// Normierte Fraunhofer-Intensität bei senkrechtem, ebenem Wellenzug.
// Alle drei Längen in derselben Einheit. Richtung = Sinus des Winkels zum Lot.
function spaltF(lambda,breite,mitte,anzahl,richtung){
 if(![lambda,breite,mitte,richtung].every(Number.isFinite)||!Number.isInteger(anzahl)||anzahl<1||anzahl>1e5||lambda<=0||breite<=0||mitte<0||anzahl>1&&mitte<breite||Math.abs(richtung)>1)throw new RangeError('Spaltgeometrie oder Richtung prüfen');
 const w=breite*richtung/lambda,r=anzahl===1?0:mitte*richtung/lambda;
 if(!Number.isFinite(w)||Math.max(Math.abs(w),Math.abs(r))*anzahl>1e8)throw new RangeError('Phasenbereich zu groß');
 const sinc=x=>x===0?1:Math.sin(Math.PI*x)/(Math.PI*x);
 const delta=r-Math.round(r),huelle=sinc(w)**2;
 const gitter=Math.min(1,(sinc(anzahl*delta)/sinc(delta))**2);
 return {huelle,gitter,intensitaet:huelle*gitter}
}

// Ideale lineare Polarisationsfilter. Achsen in Grad, null steht für unpolarisiertes Eingangslicht.
function polfolgeO(winkel,eingang=null){
 if(!Array.isArray(winkel)||winkel.length>128)throw new RangeError('Filterfolge prüfen');
 const pruefe=a=>{if(!Number.isFinite(a)||Math.abs(a)>1e8)throw new RangeError('Winkel prüfen');return a%180};
 let vor=eingang===null?null:pruefe(eingang),I=1;
 const nach=[];
 for(let i=0;i<winkel.length;i++){
  const a=pruefe(winkel[i]);
  let t=vor===null?.5:Math.cos((a-vor)*Math.PI/180)**2;
  if(vor!==null&&Math.abs((a-vor)%180)===90)t=0;
  I*=t;nach.push(I);vor=a
 }
 return {nach,intensitaet:I}
}
