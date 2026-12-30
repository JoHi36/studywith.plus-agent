"""Numerische Regler im Widget und in der einbettenden Lernfläche prüfen, auch nach der Auflösung."""
def treffer(frame):
    # Der eigene Rahmen erkennt keine darüberliegende Navigation. Deshalb zweimal messen.
    obj=frame.evaluate("""() => {
      const regler=[...document.querySelectorAll('input[type="range"]')];
      const punkte=[],fehler=[];
      for(let j=0;j<regler.length;j++){
        const e=regler[j],b=e.getBoundingClientRect();
        if(!(b.width>0&&b.height>0)){
           fehler.push('Regler '+(j+1)+' nicht sichtbar');continue
        }
        const feld=window.plus?.inputs[j]?.id||String(j+1)
        const mitte=b.top+b.height/2;
        const rand=Math.min(20,Math.max(0,b.height*.5-1.5));
        for(const y of [mitte,mitte-rand,mitte+rand])
        for(const x of [b.left+Math.min(11,b.width*.15),b.left+b.width*.5,b.right-Math.min(11,b.width*.15)]){
           if(document.elementFromPoint(x,y)!==e)fehler.push(feld+' im Widget verdeckt');
           punkte.push([feld,x/innerWidth,y/innerHeight])
        }
      }
      return {punkte,fehler,anzahl:regler.length}
    }""")
    box=frame.frame_element()
    aussen=box.evaluate("""(f,pts) => {
        const b=f.getBoundingClientRect(),fehler=[],orte=[];
        const w=f.offsetWidth,h=f.offsetHeight;
        for(const [id,fx,fy] of pts){
          const x=b.left+(f.clientLeft+fx*f.clientWidth)*b.width/w;
          const y=b.top+(f.clientTop+fy*f.clientHeight)*b.height/h;
          orte.push([id,Math.round(x),Math.round(y)]);
          if(!(x>=0&&y>=0&&x<innerWidth&&y<innerHeight))fehler.push(id+' außerhalb der Lernfläche');
          else if(document.elementFromPoint(x,y)!==f)fehler.push(id+' vom Player verdeckt')
        }
        return {orte,fehler}
    }""",obj['punkte'])
    box.dispose()
    return dict(anzahl=obj['anzahl'],punkte=aussen['orte'],fehler=list(dict.fromkeys(obj['fehler']+aussen['fehler'])))
def bedienblick(frame):
    befund=treffer(frame)
    if befund['fehler']:
        frame.page.wait_for_timeout(360)
        vorher=befund
        befund=treffer(frame)
        befund['ersteMessung']=vorher
    return befund
