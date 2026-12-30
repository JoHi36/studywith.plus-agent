# Aufgabentyp und Prüfhandlung aufeinander abstimmen

## Vom Denkfehler zur Handlung

Halte die Fehlvorstellung und den richtigen Schluss vor der Umsetzung in je einem Satz fest. Wähle die kürzeste Handlung, die beide Fälle unterscheiden kann. Wer an einer Messkurve eine Zeitkonstante bestimmen soll, liest sie ab oder versetzt eine Marke. Bei der Diagnose eines Defekts kann eine Gegenprobe am Modell erforderlich sein. Die Wahl der nächsten Untersuchung ist eine andere Handlung und kann eine native Entscheidungsaufgabe sein.

Die Gestaltung beginnt auf der vorhandenen Lernfläche. Sie hat bereits eine Frage, einen Prüfknopf, eine Bewertung und eine Lösung. Zeichne keine davon nach. Ein zusätzlicher Satz mit der Bedienung ist nur sinnvoll, wenn der Eingriff am Objekt nicht erkennbar ist. Gib Hinweise der jeweiligen Stufe einen klaren Zweck. Beim Aufdecken sind die eigene Messung, die gesuchte Größe und die Ursache der Abweichung unterscheidbar.

## Wann eignet sich die Messung direkt im Bild?

Für eine bekannte Strecke, die man nur umrechnet, genügt eine native Zahleneingabe. Wenn das Lernziel darin besteht, die zweite Grenze zu finden, nutze den verschiebbaren Messschenkel in scripts/messschieber.py. Verlange zuerst die volle Strecke, dann einen eigenständig erkannten Teilabschnitt und schließlich eine begründete Prognose. Details und ein vollständiger Eingabedatensatz stehen in references/szenen.md im Abschnitt „Am Bild messen“. Die Lösung muss zur selben Aufnahme, Projektionsrichtung und Vergrößerung gehören. Eine schräge Lage, eine perspektivische Aufnahme oder ein Maßstab aus einem anderen Bild können die Aussage verfälschen.

## Wiederverwendbare Formen


| Handlung | Funktion | Besonders prüfen |
|---|---|---|
| Eine Bildachse, einen Winkel oder einen Anteil bestimmen | `bildwinkel({question,solution,asset,bild,achse,strecke,punkt,ziel,abstand,rundung,tolerance,scale})` | Einheit, Pixelabstand, Messrichtung und Projektion nach jeder Bearbeitung erneut prüfen. |
| Zu einem Begriff die passende Stelle antippen | `bildmarken({question,bild,marken,breite})` | Nur mit funktionierender Tastatur im tatsächlich ausgelieferten Player einsetzen. Die Trefffläche muss auch bei der kleinsten Anzeige passen. |
| Auf einem kalibrierten Foto messen | `bildmessung({question,solution,asset,unit,bild,linie,objekt,laenge,rundung,tolerance})` | Gleiche Bildebene und unverzerrte Längen. Trage die Messpunkte am tatsächlich eingebetteten Bild ein. |
| Dauer und Frequenz aus einem Signal bestimmen | `taktmessung({question,solution,asset,marken,abtastrate,ziel,rundung,tolerance,scale})` | Vollständige Folge gleichartiger Marken und Abtastfrequenz in Hz. Sichtbare Zeitspanne und Abstände müssen zu den Daten passen. |
| Einen Messwert mit zwei bis vier Bereichen vergleichen | `intervallvergleich({question,asset,wert,bereiche,antworten})` | Native Auswahl mit Abbildung. Grenzen eingeschlossen. |
| Eine Änderung aus einer Kurve ableiten | `kurvenbilanz({question,solution,asset,unit,punkte,fenster,ziel,rundung})` | Native Zahleneingabe für die Fläche unter einem Polygonzug, einen Teil der Fläche oder den gewichteten Mittelwert. |
| Die erste fehlerhafte Zeile identifizieren | `fehlerkette({question,schritte,asset,zeilenbild})` | Native Auswahl mit fixedOrder. Ein Ausgangsfehler, alle weiteren Zeilen hängen davon ab. |
| Messen und Umrechnen | `messwert({question,solution,number,unit,tolerance,asset,scale})` | Einheit im Auftrag oder am Eingabefeld. Bei optionaler Skala muss der Zielwert erreichbar und eine falsche Antwort möglich sein. Die Toleranz ist absolut. |
| Zwei Größen oder Befunde zuordnen | `zuordnen({question,terms,asset})` | Jedes Paar hat left, right und why. Es gibt eine eindeutige Lösung. |
| Zwischen zwei Befunden wischen | `wischprobe({question,left,right,cards})` | Jede Karte trägt text oder asset, side als left oder right und ihre Begründung why. Die zwei kurzen Beschriftungen müssen zugleich lesbar sein. |
| Fälle nacheinander klassifizieren | `gegenprobe({question,groups})` | Jede Gruppe hat name und items. Formuliere den Bezugszustand explizit. Die verdeckte Ansicht verhindert Raten anhand der Gruppengröße. |
| Einen Verlauf vorhersagen | `kurve({question,x,y,values,given})` | Die Achsen tragen label, from, to und gegebenenfalls unit. Fünf bis 25 gleichmäßig verteilte Werte. Der Unterschied zwischen höchstem und tiefstem Wert beträgt mindestens ein Viertel der y-Achse. Für eine waagerechte Linie gibt es eine begründete Auswahl oder eine Messaufgabe. Ohne Einheit an y zählt der Verlauf. Eine leere Achse muss aus dem Auftrag eindeutig rekonstruierbar sein. |
| Mehrere Befunde bewerten | `befundmatrix({question,columns,rows,one,given})` | Jede Zeile enthält einen Text (text) oder einen Bildverweis (asset), dazu marks und why. Indizes beginnen bei null. Bei zwei Spalten und one erscheinen die Aussagen einzeln. Viele Spalten und lange Begriffe auf kleinen Geräten vermeiden. |
| Einen Befund begründen | `entscheidung({question,options,asset})` | Jede Option hat text, correct und why. Mindestens eine richtige und eine falsche Antwort. Mehrere richtige Aussagen werden gemeinsam bewertet. |
| Ein kurzes Gespräch beurteilen | `gespraech({turns,task})` | Mindestens zwei Rollen. Jeder Beitrag hat speaker und text. Verwende eine eigenständige native Frage als task. Der Dialog ist Textmaterial. Auf schmalen Geräten sind Beiträge auch ohne sichtbaren Zeilenwechsel verständlich. |

`asset`, `scale` und `given` sind optional. Prüfe jede Medienkennung gegen das Paket. Die Begründung erklärt, warum das beobachtete Merkmal die Entscheidung trägt. Ein automatisches Ersetzen von Begriffen erzeugt weder einen Fall noch eine höhere Stufe.

`dreistufig(meta,[einstieg,anwendung,transfer])` bündelt drei vollständige Aufträge zu einem Fragment. Die Metadaten enthalten id, title, statement, explanation und references. Bei festen Aufgaben sind verschiedene native Formen kombinierbar. Freie Bildmarken bilden eine eigene Reihe mit gemeinsamem Aufgabenbild. Bei einer Mini-App brauchen alle drei eine vollständige Szene und auswertbare Eingaben. Autorendaten wie Korrespondenz zu einer Karte gehören in einen privaten Index.

## Zwei Richtungen

Entscheide anhand des Fachinhalts über die räumliche Logik. Bei einer Strömungsrichtung liegt „links“ links. Die Funktion wischprobe bildet dies auf die native zweiseitige Matrix ab. Verwende mindestens je eine Karte beider Seiten. Halte die Bezeichnungen an den Pfeilen kurz. Ein korrektes Foto in der ersten Aufgabe kann in der nächsten Stufe mit Messwerten oder einem Ausfallmuster kombiniert werden. Prüfe auch das Foto selbst und seine Vergrößerung. Begründe pro Karte die unterscheidbare Beobachtung.

```js
const probe = wischprobe({
  question: 'In welche Richtung fließt der technische Strom?',
  left: 'Links', right: 'Rechts',
  cards: [
    {text: 'Elektronen nach rechts', side: 'left', why: 'Die negative Ladung bewegt sich entgegen der technischen Stromrichtung.'},
    {text: 'Kationen nach rechts', side: 'right', why: 'Positive Ladung bewegt sich in technischer Stromrichtung.'}
  ]
})
```

## Vom Gespräch zur Entscheidung

Für ein Gespräch genügen oft eine Frage und eine Reaktion. Gib eine Information in der Sprachprobe und eine unabhängige Beobachtung in der Frage. Wenn die Antwort schon beim Lesen der Überschrift feststeht, ändere die Prüfhandlung. Kennzeichne erfundene Gesprächssituationen im gemeinsamen Kontext. Verwende bei realen Fallberichten keine identifizierenden Personendaten. Das native Textmaterial übernimmt die Darstellung. Verzichte auf Chatblasen, eine zweite Auswahl oder einen eigenen Weiterknopf.

Wenn nach der Einordnung mehrere Gründe möglich sind, wähle für eine der Stufen eine begründete Mehrfachauswahl. Jede Begründung erklärt, warum die Beobachtung die Aussage stützt oder ihr widerspricht. Prüfe im Originalplayer zusätzlich, dass eine echte Teilmenge nicht als vollständig gewusst zählt.

## Zahlen und Modelle

- Prüfe bei Formeln die Dimension separat. Leite den Wert direkt aus dem Sachverhalt her. Erstelle eine zweite Rechnung mit den ausgegebenen Einheiten und vermeide ein bloßes Kopieren der Prüfformel.
- Bei vertauschbaren Stellen kann ein gleicher Zahlenwert in verschiedenen Einheiten eine Verwechslung verdecken. Prüfe die möglichen Werte und passe das Gitter an. Teste zwei falsch zugeordnete Faktoren und die falsche Umrechnung. Ein einzelner Testwert genügt dafür nicht.
- Zeige bei einer fest bewerteten Rechnung Ansatz, eingesetzte Zahlen, Umrechnung und Ergebnis. Runde erst am Ende. Trenne interaktive Modellparameter von klinisch validierten Grenzen oder Normwerten.
- Kopple bei einer Mini-App jede Handlung an eine fachliche Veränderung. Direktes Ziehen und der zugehörige native Regler müssen dieselbe Größe verändern. Bei zwei Reglern darf kein Feld im Startzustand schon die Lösung tragen. Prüfe einzeln falsch, beide falsch und richtig. Halte die verfügbare Breite für Zahl und Einheit bei allen Grenzwerten frei. Nutze zwei Spalten nur bei nachgewiesenem Platz.
- Verwende bei übernommenen Modellen tatsächlich benötigte Koordinaten und dokumentiere Vereinfachungen. Für große Daten aus einer zulässigen Quelle zuerst die Auflösung und den Ausschnitt anpassen. Nutze beim Einbetten die zugelassenen numerischen Datenstrukturen. Prüfe die Szene mit check_package. Ungestattete externe Ladevorgänge und Umgehungen der Ausführungsbeschränkungen sind ausgeschlossen.
- Überschreitet die Aufgabe bei schmaler Breite das Sichtfeld, reduziere konkurrierende Elemente. Eine zweite Aufgabe kann das bessere Format für die Folgerung sein. Halte beide Lernziele nachvollziehbar auseinander.

## Vor der Auslieferung

Führe die Tests aus references/pruefung.md am unveränderten Export aus. Öffne mindestens die anspruchsvollsten Fälle zusätzlich im vollständigen Originalplayer und vergleiche die Bedienung mit den Demos. Für jede selbst gezeichnete Darstellung wird vor und nach dem Eingriff sichtbar geprüft, ob direkte Beschriftungen, Ausrichtung, Kontrast und die räumliche Aussage stimmen. Ein Messprotokoll allein bestätigt das nicht.

## Quellen und physikalische Beziehungen am Modell prüfen

Eine Messreihe braucht nachvollziehbare Herkunft, Einheiten, Umrechnungen, beobachtete Werte und eine klare Trennung von Modellwerten. Speichere die Reihenfolge der Ausgangsspalten und die Rechenschritte privat. Rechne eine veröffentlichte Vergleichszahl selbst nach, ehe du die Linie oder einen Messzeiger mit der richtigen Lösung verknüpfst. Zeige keine erfundene Einheit für dimensionslose oder unbeschriftete Rohwerte.

Beispiel Verdünnung. Stelle das Lösungsmittel und die gelöste Stoffmenge getrennt dar. Wenn das Volumen auf das Doppelte wächst, muss bei gleicher Stoffmenge die Konzentration auf die Hälfte fallen. Falls Punkte eine Stoffmenge repräsentieren, prüfe die Zahl der Punkte für alle erlaubten Eingaben. Beim Mischen müssen die Stoffmengen beider Gefäße genau diejenige des Gesamtgefäßes ergeben. Ein qualitatives Farbsignal darf diesen Zusammenhang unterstützen. Ein zweiter Transferfall verlangt die beiden Teilvolumina aus gewünschter Konzentration und Endvolumen.

Prüfe für inverse Aufgaben mindestens zwei typische Fehllösungen. Lege vor der Arbeit am Bild fest, was in jedem dieser Fälle sichtbar anders sein muss. Die Antwort muss sich vor dem Aufdecken aus Beobachtung und Fachwissen herleiten lassen. Lass mindestens eine Stufe die Regel auf eine unbekannte Situation übertragen. Ein bloßes Treffen einer sichtbaren Marke genügt dafür nicht.

## Von der Aufnahme zur eigenen Messung

Für Mikroskopie, Röntgen, eine Messspur oder eine Karte mit Maßstab dient bildmessung als wiederverwendbare Vorlage. Sie erzeugt eine native numerische Antwort. Das Bild bleibt auf der Lernfläche. Die Pixelkoordinaten gehören in den privaten Entwurf.

    const stufe = bildmessung({
      question: 'Der Balken steht für 3 µm. Schätze die Zellbreite in µm.',
      solution: 'Etwa 2,2 Balken mit je 3 µm ergeben rund 7 µm.',
      asset: 'mikroskop', unit: 'µm',
      bild: [316,315], linie: [[3,306],[97,306]],
      objekt: [[52,156],[262,156]], laenge: 3,
      rundung: 1, tolerance: 1
    })

Das Zahlenbeispiel ist nur eine Rechenkontrolle. Miss für jedes neue Bild die Positionen selbst. bild enthält Breite und Höhe. linie und objekt enthalten jeweils zwei Punkte in Pixeln ab der linken oberen Ecke. laenge ist der abgebildete reale Wert des Balkens in der gefragten Einheit. rundung ist der Schritt des Sollwertes. Die absolute Toleranz muss die begründete Messunsicherheit einschließen. Vergleiche zusätzlich mit einer unabhängigen Schätzung auf dem kleinsten Bildschirm. Verwende keine Perspektivaufnahme mit Tiefenversatz, unmaßstäbliche Schemazeichnung oder unterschiedlich skalierten Achsen für diesen Quotienten. Bei klinischen Aufnahmen den Einfluss von Projektion und Vergrößerung prüfen.

Ein möglicher Lernweg beginnt mit einer Schätzung der Größenordnung am Original. Auf dem zweiten Bild bestimmt die Person selbst das Längenverhältnis. In einer dritten Aufgabe rekonstruiert sie die Skalierung eines Ausdrucks oder erklärt, welcher Messfehler beim Verändern des Bildes entsteht.

## Den Takt einer Messung bestimmen

Markiere eine eindeutige Stelle im wiederkehrenden Ereignis. Eine Messung am Beginn eines Ausschlags darf nicht am Gipfel des letzten Ausschlags enden. Bei fünf entsprechenden Punkten liegen vier Intervalle vor. Die mittlere Frequenz über das Fenster erhältst du aus der Anzahl vollständiger Intervalle geteilt durch die gesamte Dauer. Der Mittelwert einzeln berechneter Kehrwerte kann davon abweichen.

    const messung = taktmessung({
      question: 'Welche mittlere Periodendauer gehört zur markierten Folge?',
      asset: 'kraftkurve',
      marken: [22, 142, 262, 384, 502],
      abtastrate: 100,
      ziel: 'periode',
      rundung: 0.01,
      solution: 'Die fünf Kontakte begrenzen vier Zyklen. 4,80 s geteilt durch vier ergibt 1,20 s.'
    })

Die Abtastpositionen im Beispiel gehören zu einer angenommenen, vollständig markierten Messfolge. Ersetze sie durch die Daten des tatsächlich eingebundenen Bildes und prüfe die Rechnung unabhängig. Übernimm ausschließlich die dafür benötigten Quellen mit ihren Nutzungsrechten. Bei unterschiedlich langen Abständen zuerst untersuchen, ob der Unterschied physiologisch ist oder durch eine fehlende Marke entstand. Bei abweichenden realen Zeitstempeln die Rundung des Ergebnisses mit diesen Zeitstempeln gegenprüfen.

- **periode** verwendet Sekunden. **dauer** verwendet Millisekunden. Beide betreffen ein gemitteltes Intervall.
- **frequenz** gibt Hz aus. **proMinute** verwendet /min. **kreisfrequenz** gibt rad/s aus.
- Die Antwort wird auf ein Vielfaches von rundung gerundet. Die optionale Toleranz ist absolut. Verwende scale nur mit einem tatsächlich erreichbaren Zielwert. Prüfe bei 320 Pixeln, ob zur Kurve und zum Auftrag noch Platz für die native Skala bleibt.
- Unterscheide periodische und nur angenähert periodische Prozesse. Zeige ein theoretisches Signal als Modell. Bei einer Messung erkläre die Herkunft der Markierungen, die Bedeutung der Linien sowie die genaue Messgröße.

## Messwert und Bezugsbereich

Die Vorlage berechnet die zutreffenden Bereiche. Jede vorgeschlagene Antwort benennt ihre Menge über `enthalten`. Bei einem begründeten „keiner“ ist diese Menge leer. Doppelte Antwortmengen und eine fehlende richtige Lösung werden abgelehnt. Lege die Grafik unter der genannten Asset-Kennung selbst an. Übernimm dafür genau dieselben Grenzen, Einheiten und den identischen Messwert. Halboffene oder offene Bereiche brauchen eine eigene Regel.

    const bereiche = [
      {name:'A', von:18, bis:22},
      {name:'B', von:20, bis:24}
    ]
    const stufe = intervallvergleich({
      question:'Welche Toleranzbereiche enthalten 20 mm?',
      asset:'messlehre',
      wert:20,
      bereiche,
      antworten:[
        {text:'Nur A', enthalten:['A'], why:'Bei B gehört die untere Grenze dazu.'},
        {text:'Nur B', enthalten:['B'], why:'20 mm liegt auch zwischen 18 und 22 mm.'},
        {text:'Beide', enthalten:['A','B'], why:'20 mm liegt in A und genau auf der eingeschlossenen Grenze von B.'}
      ]
    })

- Gib im Alternativtext die zugänglichen Zahlen an, ohne die Zuordnung vorwegzunehmen. Nutze Linienarten, Markierungen und Beschriftungen zusätzlich zur Farbe. Prüfe den Abstand zur Intervallgrenze bei 320 Pixeln. Sind die Unterschiede optisch enger als die Strichstärke, vergrößere den Ausschnitt oder gib die Zahlen direkt an.
- Plane den nächsten Schritt an einer echten Fehlvorstellung. Bei medizinischen Messungen sind ein Referenzintervall für einzelne Werte, die Unsicherheit einer geschätzten Grenze und eine diagnostische Entscheidung verschiedene Dinge.
- Für aus Abbildungen digitalisierte Kurven die Datenherkunft, Lizenz, Achsenkalibrierung, Ableseunsicherheit und fehlende Werte dokumentieren. Eine Zeichnung bewahrt die zeitliche Auflösung eines Messgeräts meist nur teilweise. Prüfe die Zielgröße mit einer zweiten Methode oder unabhängigen Markierung. Bei Steigungen und schnellen Sprüngen kann die Zeichnung für eine quantitative Frage ungeeignet sein.

## Fehler und Folgefehler auseinanderhalten

Die lernende Person wählt die erste fehlerhafte Zeilennummer. Die Zeilen stehen in einem eigenen Material in ihrer ursprünglichen Reihenfolge. Die nativen Antworten tragen nur die Beschriftung „Fehler in Zeile 1“ und so weiter. Dadurch hebt die grüne Rückmeldung die richtige Diagnose mit der korrigierten Rechnung hervor. Besonders geeignet sind Einheitenwechsel, die Wahl einer Referenz und vertauschte Ursache und Wirkung.

    const stufe = fehlerkette({
      question:'240 m in zwei Minuten. Wo steckt der erste Fehler?',
      schritte:[
        {text:'Strecke 240 m',befund:'stimmt',why:'Die Wegmarken liegen 240 m auseinander.'},
        {text:'2 min = 100 s',befund:'ursache',why:'Eine Minute hat 60 Sekunden.',ersatz:'2 min = 120 s'},
        {text:'Tempo 2,4 m/s',befund:'folge',why:'Der Quotient passt zur falschen Zeit.',ersatz:'Tempo 2,0 m/s'}
      ]
    })

- Bei kurzen Schritten erhält die Aufgabe automatisch einen nummerierten Text. Zeilenumbrüche können im Player entfallen. Prüfe die Trennung der Schritte in der kleinsten Ansicht. Bei längeren Gleichungen oder zusätzlicher Skizze verwende ein transparentes SVG mit den nummerierten Schritten. Gib dann asset und zeilenbild mit dem Wert true an. Der Alternativtext enthält alle Schritte. Vergleiche dargestellte Zahlen und Einheiten mit den Eingabedaten. Ohne zeilenbild ergänzt der Baustein das Textmaterial automatisch.
- Verwende zwei bis fünf kurz lesbare Zeilen. Gib alle Ausgangswerte im Material oder im Auftrag an. Die Markierungen befund und ersatz werden vor dem Export in native Bewertung und Rückmeldung übersetzt.
- Der erste Fehler kann auch am Anfang oder am Ende stehen. Variiere seine Position sinnvoll. Pro Kette gibt es nur eine fehlerhafte Entscheidung. Jede folgende Zeile muss mit den falschen Vorwerten logisch stimmen und mit den korrigierten Vorwerten ein anderes Ergebnis liefern.
- Rechne beide Wege separat durch. Sicherstellen, dass ein tatsächlich richtiges Zwischenresultat keine falsche Rundung voraussetzt. Bei mehreren unabhängigen Fehlern die Aufgabe teilen oder jede Aussage einzeln werten.
- Prüfe fixedOrder im echten Player auch bei falscher Eingabe. Das Skript grundformen.py vergleicht bei diesem Merkmal die sichtbare Reihenfolge und die Beschriftung mit der Quelldatei. Alle Korrekturen und die entscheidende Begründung müssen nach dem Aufdecken verständlich sein.

## Was summiert sich im Verlauf?

Zeichne eine Kurve ohne Kartenrahmen aus denselben Punkten, mit denen du rechnest. Gib beide Achsen mit Einheiten an. Erkläre in der Frage oder Abbildung die positive Richtung und die Nulllinie. Die Lernenden sollen ihre Überlegung an einer Fläche prüfen können. Die Rückmeldung zeigt einzelne Teilflächen, Vorzeichen und einen vollständigen Rechenweg.

    const stufe = kurvenbilanz({
      question:'Wie viel Flüssigkeit bleibt bei 6 s zusätzlich im Behälter?',
      asset:'fluss',unit:'mL',punkte:[[0,0],[2,4],[4,4],[6,-4]],
      solution:'Bis 2 s fließen 4 mL zu, dann weitere 8 mL. Ab 4 s gleichen Zu- und Abfluss einander aus. Die Bilanz beträgt +12 mL.',
      ziel:'netto',rundung:1
    })

- Ordne die Punkte als Paare [x, y] mit streng steigendem x an. Zwischen den Punkten gilt lineare Interpolation. Wege mit Rücklauf oder zyklische Kurven wie Herzschleifen erfordern eine eigene Rechnung. Behandle Datenlücken nie als Messwerte.
- Ein optionales fenster [links, rechts] liegt ganz in der Messreihe. Wähle basis als Bezugslinie in y-Einheiten. Der Vorgabewert ist null.
- netto gibt die vorzeichenbehaftete Fläche an. positiv enthält nur Beiträge oberhalb der Basis. negativ enthält die Beiträge darunter mit negativem Vorzeichen. betrag addiert die Beträge der Flächen. mittel gibt den nach x gewichteten Mittelwert relativ zur Basis an. Ein bloßer Mittelwert der Stützstellen stimmt bei ungleichen Abständen meist nicht.
- faktor wandelt die Ausgangseinheit in die Zieleinheit um. Nur bei netto kann start als Anfangswert in der Zieleinheit hinzukommen. Gib die Rundungsschrittweite rundung in der Zielgröße an. Bei halben Schritten wird vom Nullpunkt weg gerundet. Gib das Rundungsziel auch in der Aufgabenstellung an, wenn das Ergebnis sonst uneindeutig wäre.
- Vergleiche mindestens einen Wert unabhängig mit der Geometrie in der tatsächlich exportierten Grafik. Prüfe einen Nulldurchgang, schiefe Intervalle und eine absichtlich falsche Rechnung, soweit im Beispiel anwendbar.

## Wie schnell ändert sich der Messwert?

Die Vorlage sekantenwert erzeugt eine native numerische Antwort. Zeichne die gemessene Kurve mit Einheiten und den beiden Ablesestellen. Die Lernenden sollen die Steigung zwischen zwei endlichen Messpunkten von der lokalen Tangente und dem Quotienten aus Endwert und Gesamtweg unterscheiden.

    const stufe = sekantenwert({
      question:'Wie schnell steigt das Volumen zwischen 2 und 5 s im Mittel?',
      asset:'fuellkurve',unit:'mL/s',
      punkte:[[0,10],[2,12],[4,24],[5,27]],fenster:[2,5],
      ziel:'steigung',rundung:1,
      solution:'Zwischen 2 und 5 s kommen 27 − 12 = 15 mL hinzu. In 3 s sind das im Mittel 5 mL/s.'
    })

- Gib mindestens zwei Punkte [x,y] in streng aufsteigender x-Reihenfolge an. Das Fenster darf zwischen Messpunkten beginnen oder enden. Dort gilt lineare Interpolation. Interpoliere nur innerhalb fachlich zusammenhängender Abschnitte.
- steigung gibt Δy / Δx an. differenz gibt Δy mit Vorzeichen aus. kehrwert steht für Δx / Δy und verlangt eine von null verschiedene Änderung. prozent berechnet die relative Änderung zum positiven Anfangswert und verwendet immer den Faktor eins. Gib Prozent und Prozentpunkte eindeutig an.
- Mit faktor werden die ersten drei Zielgrößen umgerechnet. Gib die Schrittweite rundung in der Zieleinheit an. Formuliere den Rundungsauftrag in der Frage und prüfe Vorzeichen und Dimension mit einer zweiten Rechnung. Für eine prozentual beschriftete x-Achse ist die Division durch 100 vor einer Modulberechnung wichtig.
- Entwirf für Stufe drei einen gedanklichen Wechsel. Beispiele sind dieselbe Spannung in zwei Belastungsrichtungen oder die Abgrenzung von Materialmodul und Bauteilsteifigkeit. Ein weiterer Quotient mit anderen Zahlen genügt nicht.

## Welchen Winkel zeigt die Aufnahme?

Definiere Achse und Bildlinien am ungestreckten eingebetteten Bild. Die Vorlage rechnet den kleineren Winkel der Geraden aus. Umkehren der Endpunkte ändert diesen Winkel nicht. Der Anteil wird längs der gerichteten Achse ab ihrem ersten Punkt bestimmt. Das Beispiel zeigt eine Messung in der Aufnahmeebene.

    const messung = bildwinkel({
      question: 'Welchen kleineren Winkel bilden beide Linien?',
      solution: 'Bei 100 Pixeln Lauf steigt die zweite Linie um 50 Pixel. arctan(0,5) ergibt gerundet 27°.',
      asset: 'messbild', bild: [400, 200],
      achse: [[30, 140], [350, 140]],
      strecke: [[30, 140], [130, 90]], ziel: 'winkel',
      rundung: 1, tolerance: 2
    })

Mit `ziel: 'horizontal'` die Neigung der Achse messen und die zweite Strecke weglassen. Für `ziel: 'anteil'` statt der Strecke einen Punkt angeben. Bei nicht quadratischen Bildpunkten geben zwei Werte in `abstand` die Längen pro Bildpunkt in gleicher Einheit an. Kontrolliere die Herkunft dieser Werte und Transformationen durch Ausschnitt, Streckung oder Drehung. Auf einem Röntgenbild misst du die Projektion. Die tatsächliche Verdrehung eines Knochens im Raum folgt daraus allein nicht.

## Wohin gehört die Markierung?

Verwende freie Zielmarken, wo ein örtlicher Bezug gelernt wird und der Spieler die Eingabe per Finger, Maus und Tastatur unterstützt. Prüfe alle drei Eingabewege in genau dieser Fassung. Wenn die aktive Zielmarke trotz korrekt eingestelltem Fadenkreuz nach Enter stehen bleibt, ist die Aufgabe für diese Fassung ungeeignet. Eine Messlinie mit nativer Werteingabe kann dieselbe fachliche Entscheidung zugänglich machen.

    const stufe = bildmarken({
      question: 'Wo beginnt und endet das Plateau?',
      bild: [400, 200], breite: 264,
      marken: [
        {name:'Beginn', mitte:[90,80], groesse:[76,72], why:'Ab hier bleibt die Spannung konstant.'},
        {name:'Ende', mitte:[230,80], groesse:[76,72], why:'Ab hier steigt die Spannung wieder.'}
      ]
    })

Alle Längen außer der kleinsten tatsächlichen Anzeigebreite beziehen sich auf Pixel des Ausgangsbildes. An der Wurzel `image: {asset: 'messbild', at: 'task'}` setzen. Das gemeinsame Bild darf im nächsten Schritt keine benötigte Stelle abdecken. Innerhalb des Fragments nur Punktstufen verwenden. Überlappungen, leere Bezeichnungen und Tippflächen unter 44 mal 44 Bildschirmpixeln werden in dieser Vorlage abgewiesen. Prüfe bei langen Strukturen, ob ein Rechteck falsche Nachbarstrukturen einschließt. Nutze gegebenenfalls anatomisch eindeutige Teilmerkmale. Decke bei zwei Markierungen beide Anordnungen der vorher und nachher gefragten Begriffe ab.
