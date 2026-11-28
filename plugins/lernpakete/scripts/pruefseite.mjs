#!/usr/bin/env node
/**
 * Setzt ein Lernpaket (.plus Fassung 2) in die Prüfseite von studywith.plus ein: die Lernfläche der App in ihrem
 * aktuellen Stand (frontend/src/pruefseite/main.tsx), als eine Datei. Die Ausgabe ist der Inhalt einer Seite für ein
 * Artefakt (Titel, Stil, Skript; ohne <html>-Gerüst, das setzt das Artefakt selbst).
 *
 *   node pruefseite.mjs Pharmakologie.plus [--basis https://studywith.plus/app/] [--ganz] > Pharmakologie-pruefen.html
 *   node pruefseite.mjs Paket.plus --seite frontend/dist-web/pruefseite.html --ganz > seite.html
 *
 * Ohne `--ganz` steht das Paket mit der ganzen Seite in der Ausgabe; `--ganz` gibt ein vollständiges HTML-Dokument aus,
 * etwa zum Öffnen im Browser. Die Mini-Apps zeichnen in beiden Fällen, ob als Datei oder über https: die Prüfseite trägt
 * den Rahmen einer Mini-App selbst (#1923). `--seite <datei>` nimmt statt der
 * ausgelieferten Seite eine gebaute Datei, etwa den Stand des eigenen Branches (im Ordner `frontend`:
 * `npx vite build -c vite.pruefseite.config.js`). Hinter der öffentlichen Adresse einer Branch-Vorschau gilt
 * SWP_PREVIEW_ZUGANG (Header X-Swp-Zugang); der Wert wird nie ausgegeben.
 */
import { readFile } from 'node:fs/promises';
import { parseArgs } from 'node:util';

const { values, positionals } = parseArgs({ allowPositionals: true, options: {
  basis: { type: 'string', default: 'https://studywith.plus/app/' }, seite: { type: 'string' }, ganz: { type: 'boolean', default: false } } });
if (positionals.length !== 1) {
  console.error('Aufruf: pruefseite.mjs <paket.plus> [--basis <url> | --seite <datei>] [--ganz]');
  process.exit(2);
}
const paket = JSON.parse(await readFile(positionals[0], 'utf8'));
if (paket?.format !== 'plus' || paket?.version !== 2 || !Array.isArray(paket.fragments)) {
  console.error('Das ist kein Lernpaket der Fassung 2 (format "plus", version 2, fragments).');
  process.exit(1);
}

let vorlage;
if (values.seite) {
  vorlage = await readFile(values.seite, 'utf8').catch(() => null);
  if (vorlage === null) {
    console.error(`Die Prüfseite ${values.seite} gibt es nicht; gebaut wird sie im Ordner frontend mit: npx vite build -c vite.pruefseite.config.js`);
    process.exit(1);
  }
} else {
  const basis = values.basis.endsWith('/') ? values.basis : `${values.basis}/`;
  const zugang = process.env.SWP_PREVIEW_ZUGANG;
  const response = await fetch(`${basis}pruefseite.html`, { headers: zugang ? { 'X-Swp-Zugang': zugang } : {} });
  if (!response.ok) {
    console.error(`Die Prüfseite ist unter ${basis}pruefseite.html nicht zu haben (${response.status}).`);
    process.exit(1);
  }
  vorlage = await response.text();
}
const platz = '<script type="application/json" id="paket">null</script>';
if (!vorlage.includes(platz)) {
  console.error('Die Prüfseite hat keinen Platz für das Paket; sie stammt aus einem anderen Stand.');
  process.exit(1);
}
// JSON in einem <script>: nur „</“ und die Zeilentrenner, die JavaScript nicht mag, werden umschrieben.
const daten = JSON.stringify(paket).replaceAll('</', '<\\/').replaceAll('\u2028', '\\u2028').replaceAll('\u2029', '\\u2029');
const titel = String(paket.title ?? 'Lernpaket').replaceAll('&', '&amp;').replaceAll('<', '&lt;');
const seite = vorlage.replace(platz, () => `<script type="application/json" id="paket">${daten}</script>`)
  .replace(/<title>[^<]*<\/title>/, `<title>${titel}</title>`);

if (values.ganz) process.stdout.write(seite);
else {
  // Für ein Artefakt: was im <head> steht, dann der <body>; das Gerüst setzt das Artefakt. Die Grenzen zählen nur
  // außerhalb von Skript und Stil: das Skript der App nennt selbst `<body>` (#1923).
  const grenzen = {};
  for (const tag of seite.matchAll(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>|<(\/?)(head|body)\b[^>]*>/gi)) {
    if (tag[3]) grenzen[`${tag[2]}${tag[3].toLowerCase()}`] ??= tag[2] ? tag.index : tag.index + tag[0].length;
  }
  const kopf = seite.slice(grenzen.head, grenzen['/head']);
  const rumpf = seite.slice(grenzen.body, grenzen['/body']);
  const ohneMeta = kopf.replace(/<meta charset="[^"]*">/i, '').replace(/<meta name="viewport"[^>]*>/i, '');
  process.stdout.write(`${ohneMeta}\n<meta name="claude:viewport-fit-sides" content="cover">\n${rumpf}\n`);
}
