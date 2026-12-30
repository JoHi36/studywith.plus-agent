// Statische Prüfung des in einer Aufgabe enthaltenen JS. Kein Ausführen des Paket-Codes.
// Keine Suchpfade aus einem Lernpaket oder einer Projektkonfiguration übernehmen.
import {createRequire} from 'node:module'
import {resolve,basename} from 'node:path'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'

// Die eigene Szenenbasis übergibt beim Loslassen ein einziges Objekt.
// Eine fremde Funktion mit demselben Namen begründet für sich keine Regel.
const griffSignatur={meta:{type:'problem',schema:[],messages:{ende:'Beim Loslassen gibt es nur das Griffobjekt p. p.abbruch und p.k beachten.'}},create(context){
 const grenzen=new Set(),aufrufe=[];
 return {
  FunctionDeclaration(n){
   if(n.id?.name==='interact'&&n.params[2]?.name==='end')grenzen.add(n);
  },
  CallExpression(n){
   if(n.callee.type==='Identifier'&&n.callee.name==='interact'&&n.arguments.length>=3)aufrufe.push(n);
  },
  'Program:exit'(){
   if(!grenzen.size)return;
   for(const n of aufrufe){
    let s=context.sourceCode.getScope(n);
    const suche=name=>{let b=s;while(b&&!b.set.has(name))b=b.upper;const def=b?.set.get(name)?.defs?.[0];return def?.type==='Parameter'?null:def?.node};
    if(!grenzen.has(suche('interact')))continue;
    let cb=n.arguments[2];
    if(cb?.type==='Identifier')cb=suche(cb.name);
    if(cb?.type==='VariableDeclarator')cb=cb.init;
    if(cb?.params?.length>1)context.report({node:n.arguments[2],messageId:'ende'});
   }
  }
 }
}}
export function pruefer(basis){
 const require=basis?createRequire(resolve(basis,'package.json')):createRequire(import.meta.url)
 const {Linter}=require('eslint'),globals=require('globals')
 const l=new Linter()
 const config={plugins:{swp:{rules:{'griff-ende':griffSignatur}}},languageOptions:{ecmaVersion:'latest',sourceType:'script',globals:{...globals.browser,plus:'readonly'}},
  linterOptions:{noInlineConfig:true},
  rules:{'swp/griff-ende':'error',...Object.fromEntries(['no-undef','no-const-assign','no-dupe-args','no-dupe-keys','no-duplicate-case','no-redeclare','no-unreachable','no-invalid-regexp','no-cond-assign','no-class-assign','no-setter-return','no-unsafe-finally','no-unexpected-multiline','no-fallthrough','getter-return','use-isnan','no-self-assign','no-func-assign','valid-typeof','no-unsafe-optional-chaining','no-unreachable-loop','no-compare-neg-zero','no-loss-of-precision'].map(k=>[k,'error']))}}
 return code=>l.verify(code,config,{filename:'szene.js',allowInlineConfig:false}).filter(x=>x.severity===2).map(x=>({zeile:x.line,spalte:x.column,regel:x.ruleId||'Syntax'}))
}
export function imPaket(p,pruefen){
 let geprueft=0,stufen=0,hinweise=[]
 const cache=new Map()
 for(const f of p.fragments){
  let n=0
  for(const s of [f,...(f.stufen||[])]){
   n++
   if(s.shell!=='app')continue
   stufen++
   const add=z=>hinweise.push({id:f.id,stufe:n,...z})
   if(typeof s.app!=='string'){add({regel:'Szenenquelltext fehlt'});continue}
   const starts=s.app.match(/<script\b/ig)||[]
   const scripts=[...s.app.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script\s*>/ig)]
   if(!scripts.length||starts.length!==scripts.length){add({regel:'Skriptgrenzen prüfen'});continue}
   const js=scripts.map(([,opt,src])=>/\btype\s*=\s*['"]application\/json['"]/i.test(opt)?'':src).join('\n;\n')
   if(!js.trim()){add({regel:'Kein ausführbares Skript'});continue}
   // Der Originalplayer kann in einem normalen Größenvergleich den Beginn eines Formulars lesen.
   // Das ist eine Kompatibilitätsprüfung. Die Plattformregeln gelten unabhängig davon.
   const formular=/<form\b/i.exec(js)
   if(formular)add({regel:'swp/formular-im-skript',zeile:js.slice(0,formular.index).split('\n').length,text:'Formularanfang im Skript. Für eine Datenreihe einen eindeutigen Namen verwenden. Für Eingaben die Steuerelemente des Players verwenden.'})
   if(!cache.has(js))cache.set(js,pruefen(js))
   for(const a of cache.get(js))add(a)
   geprueft++
  }
 }
 return {stufen,geprueft,verschiedeneSkripte:cache.size,hinweise}
}
if(process.argv[1]&&pathToFileURL(resolve(process.argv[1])).href===import.meta.url){
 const [, ,datei,basis]=process.argv
 if(!datei)throw Error('Aufruf mit Paketdatei und optional einem vertrauten Werkzeugordner')
 const raw=readFileSync(datei),p=JSON.parse(raw)
 let test
 try{test=pruefer(basis)}catch{console.error('ESLint und globals fehlen im angegebenen Werkzeugordner oder werden nicht unterstützt. Siehe references/pruefung.md.');process.exit(2)}
 const r=imPaket(p,test)
 console.log(JSON.stringify({datei:basename(datei),sha256:createHash('sha256').update(raw).digest('hex'),...r},null,2))
 if(r.hinweise.length||r.stufen!==r.geprueft)process.exitCode=1
}
