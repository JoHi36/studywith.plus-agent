## Prüfung der Bedienelemente im laufenden Player

Nutze für jede Mini-App die lokale Originaloberfläche und eine vergleichbare unveränderte Demo mit der gleichen Art von Eingabe. Halte Fensterbreite, Höhe, Farbschema, Zoom, Zustand der Eingabe und Systemschrift gleich. Lies nach der Initialisierung mit Playwright und Node.js die Funktionen aus scripts/spielprobe.mjs ein. Wähle jeweils den direkten sichtbaren iframe mit dem tatsächlichen Modell. Die Methode bewegt das Bild vor der Prüfung nicht. Ein verdeckter Regler muss auffallen.

    import {pruefeSzene, szenenwache} from './scripts/spielprobe.mjs'
    const wache = szenenwache(page)
    try {
      // Ab hier nur die lokale Demo öffnen und zum aktiven Rahmen wechseln
      const demo = await pruefeSzene(page, demoFrame)
      wache.pruefe('Demo', demo)
      // Nach dem Wechsel zur eigenen Aufgabe und dem Laden der Medien
      const messung = await pruefeSzene(page, aufgabenFrame, demo.snapshot)
      wache.pruefe('Start', messung)
      // Die gleiche Prüfung nach Bedienung und nach Auswertung wiederholen
      console.log(JSON.stringify(messung))
    } finally { wache.ende() }

Aktiviere die Wache vor der Navigation. Prüfe sie auch beim Warten auf die erste Eingabe. Ein sichtbarer Regler kann trotz unvollständig gezeichneter Kurve funktionieren. Brich die schnelle Einzelprobe bei einem Seitenfehler ab und sichere ein Bild der Stelle. Die Wache zählt Fehler pro Typ ohne private Meldungen oder URLs. Starte die Gegenprobe nach der Korrektur neu. Bei mehreren Bildebenen prüfe den Hinweis auf vollständig durchsichtige Ebenen von Hand. Eine einzelne leere Zeichenfläche ist ein Fehler. Die abschließende Prüfung aller Stufen und Eingabefälle bleibt erforderlich.

Beobachte und teste zuerst die echte Interaktion. Führe die Messung zum Start, nach direkter Berührung oder Tastatureingabe und nach der Auswertung aus. Wiederhole sie in beiden Farbschemata und in den drei vorgegebenen Ansichtsgrößen. Wiederhole jeden Fehlerfall nach der Korrektur. Das Skript meldet mögliche Hintergrundflächen, abgeschnittene Bedienelemente, fehlende Bilddaten, abweichende Feldstile und Überlagerungen durch den Player. Es hilft bei der Fehlersuche. Es prüft weder die medizinische Aussage noch die didaktische Qualität. Ergänze kontrollierte Screenshots, Bewertung, fachliche Abnahme und direkte Bedienversuche.

- snapshot.issues und outer haben Auswahl und Bedienung in der Mini-App und im umgebenden Fenster zum Gegenstand. Prüfe jede Meldung im Bild. snapshot.manual benennt Lücken bei Medien oder beim Pixelzugriff. Gemessene Pixel mit Deckung können zum Objekt selbst oder zu einer Abbildung gehören.
- styles vergleicht die Eigenschaften der gefundenen Bedienelemente mit einer entsprechenden Referenz. Bei fehlender Übereinstimmung die Ursache im nativen Steuerelement nachvollziehen. Ohne Referenz bleibt styles leer im Sinne von null. Bei einem unmittelbaren Eingriff ohne Standardfeld die direkte Bedienung und einen gleichwertigen zugänglichen Weg manuell nachweisen.
- Die Messung gilt für direkt eingebettete Widgets in lokalen Prüffassungen. Bei verschachtelten Rahmen, veränderten Maßstäben und WebGL ist eine gezielte Sichtprüfung zusätzlich nötig. Der Prüfer überträgt keine Daten. Prüfe nur bereits kontrollierten Code in isolierter Umgebung.

## Getrennte Eingabe und Wertung

Manche Vorlagen verwenden einen numerischen Regler mit `example` und bewerten erst das Ergebnis über ein eigenes Feld der Art `score`. Ein Beispiel muss nicht die einzige richtige Lösung sein. Prüfe das tatsächlich bewertete Feld. Die Eingabe ohne eigenes Soll darf dabei ohne persönlichen Punktwert bleiben. Andere, eigenständig bewertete Pflichtfelder bleiben erforderlich. Die Soll- und Beispielwerte stehen in der lokal verifizierten Quelldatei. Der aktive Rahmen kann diese absichtlich ausblenden.

    import {leseWertung,pruefeWertung} from './scripts/spielprobe.mjs'
    // Nach Auswertung eines richtigen Eingabebeispiels im lokalen Originalplayer
    const zustand = await aufgabenFrame.evaluate(leseWertung)
    const ergebnis = pruefeWertung(aufgabeDieserStufe.inputs, zustand)

Der positive Kontrollversuch verlangt den exakten Beispielwert und die volle Wertung aller bewerteten Felder. Er ersetzt weder die Erprobung weiterer korrekter Lösungswege noch einen gezielt falschen Versuch. Ein unbekannter Eingabetyp, eine fehlende Rückmeldung oder ein unerwarteter Wert blockiert die Bestätigung. Warte bei dynamischen Seiten auf den aktiven sichtbaren Rahmen. Prüfe vor und nach dem Aufdecken, dass die sichtbare Aufgabe und die abgefragte Wertung zusammengehören. Erneut geladene Rahmen müssen neu ermittelt werden.

## Zwei Messgrößen auf einer kleinen Lernfläche

Bei zwei Reglern zuerst die aktuellen Texte und Zahlen mit den längsten möglichen Einheiten bei 320 × 620 prüfen. In der realen Lernansicht kann die Schaltfläche zum Prüfen den unteren Regler überdecken, auch wenn beide im Rahmen selbst gut aussehen. Prüfe deshalb neben der Trefferfläche im Rahmen auch die Abbildung dieser Punkte im äußeren Player mit `sichtbereich`. Wähle je nach Messaufgabe nebeneinander angeordnete native Regler oder eine kompaktere Darstellung des Modells. Behalte den regulären Berührungsbereich und die Schriftgrößen der Vorlage bei.

Beispiel für zwei kurze Regler im bereits vorhandenen Container der Mini-App bei passender Breite

    Object.assign(platz.style, {
      display: 'grid',
      gridTemplateColumns: 'repeat(2,minmax(0,1fr))',
      alignItems: 'end'
    })
    for (const feld of plus.inputs) {
      platz.append(plus.control(feld.id, { format: v => v + ' mL' }))
    }

Das Beispiel gilt für zwei Volumina. Prüfe mit sehr unterschiedlichen Startwerten, ob Berührung, Tastatur und Eingriff am Modell denselben Zahlenwert setzen. Kontrolliere nach dem Aufdecken, ob die Person ihren eigenen Wert und das korrekte Ergebnis unterscheiden kann.

In einem Modell mit zwei einstellbaren Größen müssen die Bedingungen eine Lösung eindeutig festlegen oder das Bewertungsschema alle gültigen Lösungen akzeptieren. Bei einer Mischung kann dieselbe Konzentration für viele Volumina gelten. Die zweite unabhängige Bedingung ist dann beispielsweise das Endvolumen.

## Ränder und Text innerhalb der Zeichnung

Die Messung der äußeren Fläche kann eine fehlende Ziffer an einer Achse übersehen. Nur auf der eigenen netzisolierten lokalen Prüfseite vor der ersten Navigation zusätzlich die Beobachtung laden.

    await page.addInitScript({path: 'scripts/beschriftung.js'})

Die Python-Prüfungen laden diese Beobachtung bereits lokal. Sie gehört weder in das Lernpaket noch in die Produktionsseite. Der Prüfer zeichnet keine zusätzlichen Elemente. Er protokolliert Textausdehnungen aus den Browsermaßen, der Ausrichtung und der aktuellen Transformation. Die Messung gilt für direkt gezeichneten 2D-Text auf sichtbaren Canvas-Elementen mit vollständigem Löschen zwischen den Bildern. In snapshot.beschriftung stehen die Anzahl und alle Funde. Ein leerer Bericht ergibt keinen Nachweis für nicht gemessene Schrift. Prüfe manuell auch gedrehte, eingebettete und überlagerte Texte, lokale Ausschnitte, Texturen, Teilaktualisierungen, Vektorgrafiken sowie den Zustand nach falscher Lösung. Überlappungen sind Hinweise zur Bildkontrolle.

Die Positionsprüfung wartet bei einer tatsächlichen Größenänderung auf eine stabile Lernfläche und bewahrt die Zwischenmessungen in laeufe. Ein dauerhaft verdeckter Regler, ein bewegter Rahmen ohne stabilen Messpunkt oder ein vollständig angeschnittener Zahlenwert bleiben ein Fehler. Prüfe im besonders engen Format auch die längste Zahl mit Einheit und beide Enden jeder Skala.

Wenn der Browser die Pixelgröße einer Leinwand ändert, verwirft er deren altes Bild. Die Schriftprobe wartet bei unterschiedlich großen alten und neuen Pixelbildern kurz auf die nächste Zeichnung. Sie bewahrt die Zwischenmaße auf. Bleibt die neue Zeichnung aus oder schneidet sie immer noch Text ab, ist die Prüfung fehlgeschlagen. Der Selbsttest enthält dafür drei eigene Versuche.

Einen Startfehler oder eine unvollständige Zeichnung immer mit dem ersten Befund aufbewahren. Einen unveränderten Stand in einem frischen Browser nochmals bedienen, den direkten Vergleich dokumentieren und den Grund vor einer Freigabe prüfen. Eine spätere erfolgreiche Einzelprobe belegt keine allgemeine Startzuverlässigkeit. Wenn eine Prüfung korrigiert wird, die betroffene Versuchsgruppe am unveränderten Paket erneut vollständig ausführen.

## Gleiche Bedeutung auf jeder Stufe

Am ersten Durchgang ordnet man einer Farbe eine Bedeutung zu. Bewahre diese Zuordnung auch beim Wechsel der Reihenfolge. Ändert sich eine Einheit, soll ihre Bedeutung beim Wechsel im Bild ablesbar bleiben. Die unterscheidenden Wörter dürfen bei Verkleinerung nicht verschwinden. Nutze unter anderem eine zweite Eigenschaft wie Punktform oder Strichart.

Miss mit echten Bildschirmfotos in jedem Farbmodus separat. Lege für jede Stufe die Zuordnung zwischen sichtbarem Begriff und Kernfarbe fest. Bei einer beschrifteten Kurve kann es der meistverwendete gesättigte RGB-Wert in einem engen Ausschnitt um die Legende sein. Kontrolliere den Ausschnitt, das Rendering der Schrift und die Zuordnung am Bild. Die Reihenfolge darf sich ändern.

    from farbprobe import rollen
    rollen([{"Lage": (255,195,103), "Bewegung": (129,209,205)},
            {"Bewegung": (129,209,205), "Lage": (255,195,103)}])

Die Funktion erwartet mindestens zwei Aufnahmen mit mindestens zwei benannten Rollen und drei ganzzahligen sRGB-Komponenten je Rolle. Sie warnt bei fehlenden Begriffen, identischen Rollenfarben und mehr als 18 Einheiten euklidischer Abweichung im RGB-Raum. Bei Verläufen sollten Messpunkte an eindeutig vergleichbaren Stellen liegen. Dieser Test prüft Gleichbleiben und keine wahrnehmungspsychologische Unterscheidbarkeit.

## Eine Abbildung vor der Bewertung prüfen

Beschrifte Projektionen, Länge auf einem Weg und direkte Entfernung verschieden. Setze Maßlinien an den betreffenden Abschnitt. Starte bei einer Antwort, die ein Verfahren fälschlich einbezieht, mit dem Hinweis auf den Auswertefehler. Bei einer ausdrücklich gesuchten Fehlerstelle muss die gesuchte Zeile offen bleiben. Zeige bei einem Ergebnis, das sich über mehrere Stufen aufbaut, die Herkunft der jeweils neu eingeführten Größe. Gleiche die sichtbare Rechnung in einer richtigen und einer falschen Auflösung mit der tatsächlich gewählten Eingabe ab. Prüfe, ob die Aufgabe auch verständlich bleibt, wenn jemand mit Stufe 3 beginnt.

### Vergleichsmessungen innerhalb einer Reihe verwenden

Bei mehreren Aufgaben mit derselben lokalen Demo genügt eine nachweislich unveränderte Messung der Bedienelemente der Vorlage. Jede neue Aufgabe selbst im Originalplayer bedienen und mit ihren eigenen Aufnahmen beurteilen. `scripts/referenzlauf.mjs` ist ein Hilfsmittel auf dem Testrechner. Es gehört weder in die Lernfläche noch in ein Paket.

1. Spiele die geprüfte Originaldemo mit aktiver Szenenwache durch. Sichere die gemessenen Zustände `start`, `eingriff` und `offen` in dieser Reihenfolge, die drei PNG-Dateien und das JSON-Protokoll. Prüfe die Bilder visuell. Die Vergleichsprobe selbst hat `styles: null`, da erst die Aufgabe gegen diese Vorlage gemessen wird.
2. Erfasse in `stand` die Felder `sprache`, `thema`, `breite`, `hoehe`, `farbmodus`, `skala`, `touch` und `umgebung`. Breite und Höhe sind CSS-Pixel, die Skala der Gerätepixelfaktor. Die Umgebung ist eine Zuordnung von stabilen Bezeichnungen zu den SHA-256-Werten aller relevanten lokalen Dateien und Einstellungen. Nutze mindestens `player`, `demo`, `pruefer` und `browser`. Erfasse auch CSS, eingebettete Skripte, Schriftarten und Browseroptionen. Bei unklarer Herkunft, externen oder veränderlichen Inhalten die Demo frisch messen.
3. `referenzMarke(stand, protokoll, bilder)` verarbeitet die JSON-Datei als Buffer und die drei PNGs als Liste von Buffern. Sichere den Rückgabewert vor der Arbeit am Kandidaten getrennt von den Messdaten. Für die spätere Prüfung alle Hashes aus der aktuellen Umgebung neu bilden. `referenzLesen(marke, aktuellerStand, protokoll, bilder)` liefert bei exakter Übereinstimmung den Bezug für `pruefeSzene(page, frame, referenz)`. Bei Abweichung die Originaldemo noch einmal aufrufen. Ändere die gespeicherte Marke dafür nicht nachträglich.
