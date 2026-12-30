// Direkte Treffer bleiben vorrangig. In der Nähe zählt nur ein eindeutiges sichtbares Ziel.
// Alle Maße beziehen sich auf die aktuell gerasterte Ansicht, einschließlich Drehung und Beschnitt.
function feintreffer(ids,n,wahl,u,v,kante,radius){
 if(!Number.isInteger(n)||n<2||n>818||!ids||ids.length!==n*n||!Array.isArray(wahl)||wahl.length<2||wahl.length>28||
    !Number.isInteger(u)||!Number.isInteger(v)||u<0||u>=n||v<0||v>=n||!Number.isFinite(kante)||kante<1||
    !Number.isInteger(radius)||radius<1||radius>10)return 0;
 const index=ids[v*n+u];
 if(index&&wahl[index-1])return index;
 const t=Math.min(36,Math.floor(radius*n/kante));
 let nah=0;
 for(let i=Math.max(0,v-t);i<=Math.min(v+t,n-1);i++)for(let j=Math.max(0,u-t);j<=Math.min(u+t,n-1);j++){
  if((i-v)**2+(j-u)**2>t*t)continue;
  const h=ids[i*n+j];
  if(!h||!wahl[h-1])continue;
  if(nah&&wahl[h-1]!==wahl[nah-1])return 0;
  nah=h
 }
 return nah
}
