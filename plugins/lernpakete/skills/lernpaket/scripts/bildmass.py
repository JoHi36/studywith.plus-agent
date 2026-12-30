"""Abmessungen aus PNG-, JPEG- und WebP-Köpfen, ohne Decoder. Kein Ersatz für die Sichtprobe im Player."""
import base64

def mass(b,typ):
    def lese(i,n,order='big'):
        if i<0 or i+n>len(b):raise ValueError('Bildkopf endet vor der Größenangabe')
        return int.from_bytes(b[i:i+n],order)
    def le(i,n):return lese(i,n,'little')
    if typ=='image/png' and b.startswith(b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR'):
        w,h=lese(16,4),lese(20,4)
    elif typ=='image/webp' and b[:4]==b'RIFF' and b[8:12]==b'WEBP':
        if le(4,4)+8!=len(b):raise ValueError('WebP-Länge passt nicht zum Dateiinhalt')
        art=b[12:16]
        if le(16,4)+20>len(b):raise ValueError('Erster WebP-Abschnitt ist unvollständig')
        if art==b'VP8X' and le(16,4)==10:
            w,h=le(24,3)+1,le(27,3)+1
        elif art==b'VP8L' and le(16,4)>=5 and b[20:21]==b'\x2f':
            bits=le(21,4)
            w,h=1+(bits&16383),1+((bits>>14)&16383)
        elif art==b'VP8 ' and le(16,4)>=10 and b[23:26]==b'\x9d\x01\x2a':
            w,h=le(26,2)&16383,le(28,2)&16383
        else:raise ValueError('Unbekannter WebP-Bildkopf')
    elif typ=='image/jpeg' and b[:2]==b'\xff\xd8':
        i=2
        while i<len(b) and b[i]==255:
            while i<len(b) and b[i]==255:i+=1
            marker=lese(i,1)
            i+=1
            if marker in (0xDA,0xD9):raise ValueError('JPEG ohne Bildmaße')
            if marker==1 or 0xD0<=marker<=0xD7:continue
            n=lese(i,2)
            if n<2 or i+n>len(b):raise ValueError('Ungültige JPEG-Segmentlänge')
            if 0xC0<=marker<=0xCF and marker not in (0xC4,0xC8,0xCC):
                if n<8:raise ValueError('Unvollständige JPEG-Größenangabe')
                w,h=lese(i+5,2),lese(i+3,2)
                break
            i+=n
        else:raise ValueError('JPEG-Größenangabe fehlt')
    else:raise ValueError('Typ und Bildinhalt widersprechen sich oder das Bildformat ist unbekannt')
    if min(w,h)<1:raise ValueError('Bild ohne sichtbare Fläche')
    return w,h

def pruefe_bilder(assets):
    probleme=[]
    summe=0
    for a in assets:
        name=a.get('id','?')+' · '
        try:
            b=base64.b64decode(a['data'],validate=True)
            summe+=len(b)
            if len(b)>400000:probleme.append(name+str(len(b))+' Byte, Vorgabe höchstens 400 kB')
            if a.get('type')=='image/svg+xml':continue
            w,h=mass(b,a.get('type'))
            if max(w,h)>1200:probleme.append(name+str(w)+' × '+str(h)+' Pixel, längste Bildseite höchstens 1.200 Pixel')
        except (ValueError,TypeError,KeyError) as ex:probleme.append(name+str(ex))
    if summe>64000000:probleme.append('Bilddaten im Paket überschreiten 64 MB')
    return probleme
