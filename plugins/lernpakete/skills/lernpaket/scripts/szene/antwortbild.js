// Bei aufgedeckter Musterlösung immer die erwarteten Werte für das Bild verwenden.
// Die Eingaben bleiben beim Player und sind weiter für den Vergleich sichtbar.
// Sobald Lernende nach der Wertung weiterprobieren, anzeigen, was sie verändern.
// Vorwert nur lokal aus demselben Versuch übernehmen, beim Wechsel verwerfen.
function antwortbild(p,vorher=null){
 if(!p||!Array.isArray(p.inputs)||!p.inputs.length||p.inputs.length>16)throw Error('Eingaben für das Antwortbild fehlen');
 const offen=!!p.open,aktuell=[];
 const ziel=p.inputs.map(f=>{
  if(f.kind!=='number'||typeof f.id!=='string'||!f.id.length||!Number.isFinite(f.min)||!Number.isFinite(f.max)||f.min>f.max)throw Error('Numerische Eingabe erwartet');
  const v=p.value(f.id),w=offen?p.result(f.id)?.expected:v;
  if(![v,w].every(u=>Number.isFinite(u)&&u>=f.min-1e-8&&u<=f.max+1e-8))throw Error('Kein gültiger Modellzustand');
  aktuell.push(v);
  return w
 });
 const weiter=!!(offen&&p.live&&vorher?.offen&&(vorher.weiter||aktuell.some((w,i)=>w!==vorher.aktuell[i])));
 return {offen,weiter,aktuell,daten:weiter?aktuell.slice():ziel}
}
