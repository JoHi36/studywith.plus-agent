# Säure-Base-Gleichgewicht interaktiv erkunden

Verwende `scripts/szene/protolyse.js` für eine verdünnte wässrige Lösung mit höchstens einem einprotonigen Paar. Lass die Lernenden eine Vorhersage an der echten Kurve, einer Probe oder einem Vorrat verändern. Die Eingaben unten, die Abgabe und die Auflösung liefert der Player. Beschrifte eingestellte Mengen, Konzentration, Temperaturannahme und Messwert eindeutig. Prüfe das Szenario auch in der schmalen Ansicht. Farbe allein reicht für eine Entscheidung nicht aus.

## Rechnen

`protolyse(pKs, saeure, base, hcl, naoh, pKw)` erwartet formale Konzentrationen in mol/L nach dem Mischen. Für die saure und die basische Form desselben Paars sind beispielsweise Essigsäure und Natriumacetat oder Ammoniumchlorid und Ammoniak zulässig. Verwende für NH₃ den pKₛ von NH₄⁺. Gib ohne schwaches Paar ausdrücklich `null, 0, 0` an. Starke Säure und starke Base sind vollständig dissoziierte einwertige Äquivalente und standardmäßig null. Für pKw gilt standardmäßig 14 bei ungefähr 25 °C.

`titrierpunkt(pKs, saeure, base, hcl, naoh, ml, zugabe, staerke, pKw)` erwartet dieselben Konzentrationen vor der Zugabe, Probenvolumen und Zugabe in mL und die positive Konzentration der Maßlösung in mol/L. Positives Volumen steht für NaOH, negatives für HCl. Die Funktion berücksichtigt die Volumenänderung. Die pH-Werte von Mischungen dürfen nicht arithmetisch gemittelt werden.

Beide Funktionen liefern `ph`, `poh`, die Konzentrationen `h`, `oh`, `ha` und `a` für Oxonium, Hydroxid, Säureform und Baseform sowie `beta` in mol/(L · pH-Einheit). Die differentielle Pufferkapazität enthält den Wasserbeitrag und setzt konstantes Volumen voraus. Die Nullstelle der monotonen Ladungsbilanz wird auf der pH-Skala durch Intervallhalbierung bestimmt. `ha + a` muss der analytischen Gesamtkonzentration des Paars entsprechen.

Zulässig sind endliche Zahlen, je Konzentration 0 bis 1 mol/L, pKₛ 0 bis 16 und pKw 11 bis 16. Probenvolumen ab 0,001 mL, Volumina bis 100 000 mL. Die Maßlösung hat positive Konzentration. Außerhalb dieser Grenzen entsteht ein RangeError. Nutze das Modell für verdünnte Beispiele. Es fehlen Aktivitätskorrekturen, weitere Protolyse- und Komplexstufen, Niederschläge und Gasaustausch. Für den offenen Blutpuffer sind eigene Randbedingungen nötig.

## Lernziele und Kontrolle

1. Miss die Neutralität beim Titrieren starker einwertiger Säuren. Bei 25 °C kann sie mit dem Äquivalenzpunkt zusammenfallen.
2. Lass eine schwache Säure bei halber Umsetzung untersuchen. Die Gleichheit von pH und pKₛ ist für gleiche Gleichgewichtsaktivitäten exakt, bei gleichen eingesetzten Stoffmengen meist nur näherungsweise erfüllt.
3. Variiere die Pufferkonzentration bei gleichem Verhältnis. Prüfe den pH nach einer vorgegebenen Zugabe oder die zusätzliche Stoffmenge bis zur Grenze. Bei der Titration einer schwachen Säure mit starker Base ist der Äquivalenzpunkt basisch.

Rechne jede Stufe vorab unabhängig über Stoffmengen, Kontrollwerte und Erhaltungsgleichungen nach. Nimm bei steilen Kurven den Äquivalenzpunkt exakt ins Zeichenraster auf. Falls mehrere Einstellungen denselben sichtbaren Messwert erreichen, präzisiere das Ziel oder akzeptiere alle gleichwertigen Lösungen. Teste Ziehen, Tippen, Tastatur, native Eingabe, Rückmeldung und Neustart.


## Mehrere Dissoziationsstufen

Für Verteilungsdiagramme bei vorgegebenem pH verwende `scripts/szene/verteilung.js`. Die reine Funktion `saeureAnteile(pH,stufen)` nimmt ein bis sechs aufsteigend geordnete makroskopische pKₐ-Werte an. Sie gibt `anteil` vom vollständig protonierten Teilchen bis zur letzten Stufe und die mittlere Zahl `abgegeben` der abgegebenen H⁺ zurück. Die mittlere Ladungszahl erhält man durch Subtraktion dieses Wertes von der Ladungszahl der vollständig protonierten Spezies. Grenzen für den pH sind −2 bis 16, für pKₐ −5 bis 20.

Der pH ist vorgegeben. Komplexbildung, konkurrierende Reaktionen und veränderliche Aktivitätskoeffizienten liegen außerhalb dieses Modells. Belege die Konstanten und lege Bedingungen und Rundung offen. An einem pKₐ sind zwei **benachbarte** Anteile gleich, bei mehr als zwei Teilchenarten nicht zwangsläufig jeweils 50 Prozent. Prüfe Summennormierung, Grenzwerte und Quotienten unabhängig mit dem Massenwirkungsgesetz. Stelle die relevanten Linien zusätzlich über die Strichart heraus. Vermeide zu kleine Zielfenster. Biete bei feiner Teilung eine gut erreichbare Feinbewegung und eine zur sichtbaren Genauigkeit passende Toleranz an.
