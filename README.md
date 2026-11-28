# studywith.plus für deinen Agenten

Mach aus deinen Folien und PDFs ein Lernpaket für [studywith.plus](https://studywith.plus): Dein Agent prüft die Quelle, legt mit dir den Lernkern fest, baut die Fragmente, du spielst jedes auf der Lernfläche durch, und mit einem Login landet es unter „Von mir erstellt“. Ein neues Kapitel wird eine neue Version, dein Lernstand bleibt.

## Claude Code

```text
/plugin marketplace add JoHi36/studywith.plus-agent
/plugin install lernpakete@studywith-plus
```

Beim ersten Aufruf öffnet sich studywith.plus. Melde dich an und bestätige „Verbinden“. Danach zum Beispiel:

```text
Mach aus ~/Vorlesungen/Pharmakologie ein Lernpaket für studywith.plus.
```

## Claude-App, ChatGPT und andere Agenten

Füge den Connector unter Einstellungen → Connectors hinzu:

```text
https://studywith.plus/app/mcp
```

Oder sag deinem Agenten: „Lies https://studywith.plus/app/lernpakete/anleitung.md und folge ihr.“

## Zugang und Daten

Der Zugang gilt 90 Tage. Du siehst und widerrufst ihn auf studywith.plus unter **Inhalte · Verbinden**. Was du hochlädst, liegt in deinem persönlichen Bereich. [Datenschutz](https://studywith.plus/datenschutz/erklaerung) · [Nutzungsbedingungen](https://studywith.plus/nutzungsbedingungen) · Kontakt: hallo@studywith.plus

## Lizenz

MIT
