# Wird von make_web.py nach web_feedback.py ausgeführt: Spracheingabe beim Essen.
rep(r"""            <textarea class="txt" id="foodText" rows="2" placeholder="z. B. halbes Honigbrötchen, Kaffee mit Milch, 1 Paprika"></textarea></div>""",
r"""            <div class="micbox"><textarea class="txt" id="foodText" rows="2" placeholder="z. B. halbes Honigbrötchen, Kaffee mit Milch, 1 Paprika"></textarea><button type="button" class="micbtn" id="micBtn" aria-pressed="false" aria-label="Spracheingabe (Premium)" hidden><span data-ic="mic"></span><span class="pbadge micprem"><span data-ic="crown"></span></span></button></div>
            <p class="note" id="micMsg" hidden></p></div>""")
rep(r""".prem-row{""", r""".micbox{position:relative}
.micbox textarea.txt{padding-right:56px;min-height:84px;overflow-y:auto;transition:border-color .2s}
.micbox textarea.txt.listening{border-color:var(--danger);background:var(--surface)}
.micbtn{position:absolute;right:6px;top:6px;width:44px;height:44px;border-radius:12px;border:0;background:var(--go-soft);color:var(--go);display:grid;place-items:center;cursor:pointer}
.micbtn>.ic{width:22px;height:22px}
.micprem{position:absolute;top:-6px;right:-6px;padding:2px 4px}
.micprem .ic{width:11px;height:11px}
.micbtn[aria-pressed="true"]{background:var(--danger);color:#fff;animation:micp 1.2s ease-in-out infinite}
@keyframes micp{50%{box-shadow:0 0 0 7px rgba(220,60,60,.18)}}
@media (prefers-reduced-motion:reduce){.micbtn[aria-pressed="true"]{animation:none}}
.photo-pick{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.prem-row{""")
rep(r"""/* ---------- Konto-Seite ---------- */""", r"""/* ---------- Spracheingabe beim Essen ---------- */
(function(){
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition,btn=$('#micBtn'),msg=$('#micMsg'),ta=$('#foodText');
  /* Feld wächst mit dem Text mit, auch beim Tippen */
  const grow=()=>{ta.style.height='auto';ta.style.height=Math.min(ta.scrollHeight+2,Math.max(160,window.innerHeight*.4))+'px';};
  ta.addEventListener('input',grow);
  const _sub=$('#foodForm');_sub.addEventListener('submit',()=>setTimeout(grow,0));
  if(!SR)return;
  btn.hidden=false;
  let rec=null,base='',on=false,heard='';
  const say=(t,bad)=>{msg.textContent=t||'';msg.hidden=!t;msg.className=bad?'err':'note';};
  const stop=()=>{on=false;btn.setAttribute('aria-pressed','false');btn.setAttribute('aria-label','Spracheingabe');ta.classList.remove('listening');};
  /* Mahlzeit aus dem Gesprochenen erkennen */
  const SLOT_W=[['frueh',/frühstück|morgens|zum kaffee am morgen/i],['mittag',/mittag/i],['abend',/abend/i],['snack',/snack|zwischendurch|nachmittags/i]];
  /* Füllwörter entfernen, Aufzählung in Kommas umwandeln (sofort, ohne Claude) */
  /* Wortgrenzen auch für Umlaute (\b kennt kein ä/ö/ü/ß) */
  const W=(alt,tail)=>new RegExp('(^|[\\s,.;])(?:'+alt+')(?=[\\s,.;]|$)'+(tail||''),'gi');
  const NUM={ein:1,eine:1,einen:1,einem:1,einer:1,eins:1,zwei:2,drei:3,vier:4,'fünf':5,sechs:6,sieben:7,acht:8,neun:9,zehn:10,elf:11,'zwölf':12};
  const cap=x=>x?x.charAt(0).toLocaleUpperCase('de-DE')+x.slice(1):x;
  function tidy(t){
    let x=' '+t+' ';
    x=x.replace(W('ich|wir'),'$1')
       .replace(W('habe|hab|hatte|hatten|haben|esse|aß|trinke|trank|gab es|gab\'s|gibt es'),'$1')
       .replace(W('heute|gestern|eben|gerade|vorhin|also|ähm|äh|öhm|hm|ja|noch|dann|danach|außerdem|und zwar|bitte|mal|so ungefähr|ungefähr|etwa|trag(?:e)? (?:mal )?ein|eintragen'),'$1')
       .replace(W('(?:zum|zu|als|beim|am|im|über den|den ganzen) (?:frühstück|mittag(?:essen)?|abend(?:essen|brot)?|snack|nachmittag|vormittag|morgen|tag)'),'$1')
       .replace(W('morgens|mittags|abends|nachmittags|vormittags|zwischendurch'),'$1')
       .replace(W('gegessen|getrunken|gefrühstückt|genascht|verdrückt|zu mir genommen|gehabt'),'$1')
       .replace(/[.;]/g,',');
    /* „und“ trennt Lebensmittel, außer bei typischen Beilagen („Brötchen mit Käse und Butter“) */
    x=x.replace(new RegExp('(^|[\\s,])(?:und|sowie|plus)(?=\\s)(?!\\s+(?:milch|zucker|käse|butter|honig|marmelade|ketchup|senf|sahne|soße|sauce|dressing|mayo|mayonnaise)(?=[\\s,]|$))','gi'),',');
    return x.split(',').map(p=>p.replace(/\s+/g,' ').trim()).filter(Boolean).map(p=>{
      /* Zahlwort am Anfang als Ziffer: „zwei Brötchen“ → „2 Brötchen“, „einen Kaffee“ → „1 Kaffee“ */
      p=p.replace(/^(?:ein|eine|einen)\s+(halbe[snm]?)\s+/i,'$1 ');
      const m=/^(\S+)\s+(.+)$/.exec(p);
      if(m&&NUM[m[1].toLowerCase()]!==undefined)p=NUM[m[1].toLowerCase()]+' '+cap(m[2]);
      else if(m&&/^(halbe[snm]?|halb)$/i.test(m[1]))p='½ '+cap(m[2]);
      return cap(p);
    }).join(', ');
  }
  async function refine(raw,local){
    const rbase=base;
    if(!sampleFn){say('Gestoppt. Passt alles? Dann auf „Auswerten und eintragen“ tippen.');return;}
    say('Claude macht daraus eine Liste …');
    try{
      const r=await sampleFn.json('Jemand hat per Sprache gesagt, was gegessen oder getrunken wurde. Mach daraus eine kurze Liste NUR der Lebensmittel und Getränke mit Menge, so wie man sie in ein Ernährungstagebuch schreibt. Keine Füllwörter, keine Zeitangaben, nichts erfinden, Mengen und Zubereitung beibehalten. Korrekte deutsche Rechtschreibung und Grammatik: Substantive groß, jeder Eintrag beginnt groß, Nominativ statt Akkusativ („ein großer Kaffee“ statt „einen großen Kaffee“), Mengen als Ziffern („2 Brötchen mit Käse“, „1 Banane“, „½ Brötchen“), Hörfehler der Spracherkennung sinnvoll korrigieren (z. B. „Brezel“ statt „Brösel“, wenn klar gemeint).\nGesagt: «'+raw.slice(0,600)+'»\nAntworte NUR mit einem JSON-Array aus Strings, z. B. ["2 Brötchen mit Käse","Kaffee mit Milch"]. Ist nichts Essbares dabei, antworte mit [].',{modelTier:'quick'});
      if(on||ta.value!==local)return;  /* inzwischen selbst geändert: nichts überschreiben */
      if(Array.isArray(r)&&r.length){const list=r.filter(x=>typeof x==='string'&&x.trim()).slice(0,12).map(x=>x.trim()).join(', ');
        if(list){ta.value=(rbase?rbase+', ':'')+list;grow();}}
      say('Passt die Liste? Dann auf „Auswerten und eintragen“ tippen. Du kannst sie vorher noch ändern.');
    }catch(e){say('Passt alles? Dann auf „Auswerten und eintragen“ tippen.');}
  }
  /* Zuhören läuft, bis erneut getippt wird. Handys beenden nach Sprechpausen von selbst, dann wird still neu gestartet. */
  let spoken='',cur='',idleT=null,ended=true;
  const show=()=>{const t=(spoken+' '+cur).trim();ta.value=(base?base+', ':'')+t;grow();ta.scrollTop=ta.scrollHeight;};
  const armIdle=()=>{clearTimeout(idleT);idleT=setTimeout(()=>{if(on){on=false;say('');try{rec.stop();}catch(e){}}},60000);};
  function listen(){
    try{rec=new SR();}catch(e){finish();say('Die Spracheingabe ist in diesem Browser nicht verfügbar.',true);return;}
    rec.lang='de-DE';rec.interimResults=true;rec.continuous=false;rec.maxAlternatives=1;cur='';ended=false;
    rec.onresult=ev=>{let fin='',tmp='';for(let i=0;i<ev.results.length;i++){const r=ev.results[i];(r.isFinal?(fin+=r[0].transcript+' '):(tmp+=r[0].transcript+' '));}
      cur=(fin+tmp).trim();heard='x';armIdle();show();};
    rec.onerror=ev=>{const c=ev.error;if(c==='no-speech'||c==='aborted')return;
      on=false;say(c==='not-allowed'||c==='service-not-allowed'?'Bitte erlaube der Seite den Zugriff aufs Mikrofon (Einstellungen des Browsers).':c==='network'?'Für die Spracheingabe braucht der Browser Internet.':'Die Spracheingabe hat nicht geklappt. Bitte noch einmal versuchen.',true);};
    rec.onend=()=>{ended=true;if(cur){spoken=(spoken+' '+cur).trim();cur='';}
      if(on){try{listen_again();}catch(e){on=false;finish();}}else finish();};
    rec.start();
  }
  function listen_again(){listen();}
  function finish(){
    clearTimeout(idleT);stop();
    const t=spoken.trim();spoken='';cur='';
    if(!t){if(!(msg.classList.contains('err')&&!msg.hidden))say(base?'Gestoppt. Zum Weitersprechen wieder aufs Mikrofon tippen.':'');ta.value=base;grow();return;}
    if(msg.classList.contains('err')&&!msg.hidden){ta.value=(base?base+', ':'')+t;grow();return;}
    const sl=SLOT_W.find(([k,re])=>re.test(t));
    if(sl&&slot!==sl[0]){slot=sl[0];renderSlotSeg();}
    const local=tidy(t)||t;
    ta.value=(base?base+', ':'')+local;grow();
    refine(t,ta.value);
  }
  btn.addEventListener('click',()=>{
    if(on){on=false;btn.setAttribute('aria-pressed','false');ta.classList.remove('listening');say('Gestoppt.');try{rec.stop();}catch(e){}
      setTimeout(()=>{if(!ended){try{rec.abort();}catch(e){}}},1500);return;}
    if(!ended)return;
    if(needPremium())return;
    base=ta.value.trim().replace(/[,\s]+$/,'');spoken='';cur='';heard='';
    on=true;btn.setAttribute('aria-pressed','true');btn.setAttribute('aria-label','Spracheingabe beenden');ta.classList.add('listening');
    say(base?'Ich höre zu … sprich einfach weiter. Zum Beenden aufs Mikrofon tippen.':'Ich höre zu … sag, was du gegessen hast. Zum Beenden nochmal aufs Mikrofon tippen.');
    armIdle();
    try{listen();}catch(e){on=false;finish();say('Die Spracheingabe konnte nicht starten.',true);}
  });
})();

/* ---------- Konto-Seite ---------- */""")
