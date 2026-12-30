// Treffer im Einbuchstabencode, von eins gezählt. Keine Vorhersage der Belegung.
function nMotive(kette,stelle=0,ersatz=''){
 const erlaubt='ACDEFGHIKLMNPQRSTVWYU';
 if(typeof kette!=='string'||kette.length<1||kette.length>512||
  typeof ersatz!=='string'||!Number.isInteger(stelle)||stelle<0||stelle>kette.length||
  (stelle===0?ersatz!=='':ersatz.length!==1||!erlaubt.includes(ersatz)))
  throw new RangeError('Eine Peptidkette und höchstens einen gültigen Austausch angeben');
 for(let i=0;i<kette.length;i++){
  if(!erlaubt.includes(kette[i]))throw new RangeError('Unbekannter Aminosäurecode')
 }
 const folge=stelle?kette.slice(0,stelle-1)+ersatz+kette.slice(stelle):kette;
 const anker=[];
 for(let i=0;i+2<folge.length;i++){
  if(folge[i]==='N'&&folge[i+1]!=='P'&&(folge[i+2]==='T'||folge[i+2]==='S'))anker.push(i+1)
 }
 return {folge,anker}
}
