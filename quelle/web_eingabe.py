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
  function tidy(t){
    let x=' '+t.toLowerCase()+' ';
    x=x.replace(/\b(heute|gestern|eben|gerade|vorhin|so|also|ähm|äh|hm|ja|noch|dann|danach|außerdem|und zwar|bitte|trag(e)? (mal )?ein|eintragen)\b/g,' ')
       .replace(/\b(zum|zu|als|beim|am|im|über den|den ganzen) (frühstück|mittag(essen)?|abend(essen|brot)?|snack|nachmittag|vormittag|morgen|tag)\b/g,' ')
       .replace(/\b(morgens|mittags|abends|nachmittags|vormittags|zwischendurch)\b/g,' ')
       .replace(/\b(ich|wir) (habe|hab|hatte|hatten|haben|esse|aß|trinke|trank)\b/g,' ')
       .replace(/\b(gegessen|getrunken|gefrühstückt|genascht|verdrückt|zu mir genommen)\b/g,' ')
       .replace(/\b(und|sowie|plus)\b(?! (milch|zucker|käse|butter|honig|marmelade|ketchup|senf|sahne|soße|sauce|dressing))/g,',')
       .replace(/\s*[.;]\s*/g,',').replace(/\s*,\s*(,\s*)*/g,', ').replace(/\s+/g,' ').replace(/^[\s,]+|[\s,]+$/g,'');
    return x;
  }
  async function refine(raw,local){
    if(!sampleFn)return;
    say('Claude macht daraus eine Liste …');
    try{
      const r=await sampleFn.json('Jemand hat per Sprache gesagt, was gegessen oder getrunken wurde. Mach daraus eine kurze Liste NUR der Lebensmittel und Getränke mit Menge, so wie man sie in ein Ernährungstagebuch schreibt. Keine Füllwörter, keine Zeitangaben, nichts erfinden, Mengen und Zubereitung beibehalten (z. B. „2 Brötchen mit Käse“, „Kaffee mit Milch“).\nGesagt: «'+raw.slice(0,600)+'»\nAntworte NUR mit einem JSON-Array aus Strings, z. B. ["2 Brötchen mit Käse","Kaffee mit Milch"]. Ist nichts Essbares dabei, antworte mit [].',{modelTier:'quick'});
      if(ta.value!==local)return say('');  /* inzwischen selbst geändert: nichts überschreiben */
      if(Array.isArray(r)&&r.length){const list=r.filter(x=>typeof x==='string'&&x.trim()).slice(0,12).map(x=>x.trim()).join(', ');
        if(list){ta.value=(base?base+', ':'')+list;grow();}}
      say('Passt die Liste? Dann auf „Auswerten und eintragen“ tippen. Du kannst sie vorher noch ändern.');
    }catch(e){say('Passt alles? Dann auf „Auswerten und eintragen“ tippen.');}
  }
  btn.addEventListener('click',()=>{
    if(on&&rec){rec.stop();return;}
    if(needPremium())return;
    try{rec=new SR();}catch(e){say('Die Spracheingabe ist in diesem Browser nicht verfügbar.',true);return;}
    rec.lang='de-DE';rec.interimResults=true;rec.continuous=false;rec.maxAlternatives=1;
    base=ta.value.trim().replace(/[,\s]+$/,'');heard='';
    rec.onresult=ev=>{let t='';for(let i=0;i<ev.results.length;i++)t+=ev.results[i][0].transcript;
      heard=t.trim();ta.value=(base?base+', ':'')+heard;grow();ta.scrollTop=ta.scrollHeight;};
    rec.onerror=ev=>{const c=ev.error;
      say(c==='not-allowed'||c==='service-not-allowed'?'Bitte erlaube der Seite den Zugriff aufs Mikrofon (Einstellungen des Browsers).':c==='no-speech'?'Ich habe nichts gehört. Tippe aufs Mikrofon und sprich gleich los.':c==='network'?'Für die Spracheingabe braucht der Browser Internet.':c==='aborted'?'':'Die Spracheingabe hat nicht geklappt. Bitte noch einmal versuchen.',true);};
    rec.onend=()=>{stop();
      if(msg.classList.contains('err')&&!msg.hidden)return;
      if(!heard){say('');return;}
      const sl=SLOT_W.find(([k,re])=>re.test(heard));
      if(sl&&slot!==sl[0]){slot=sl[0];renderSlotSeg();}
      const local=tidy(heard);
      ta.value=(base?base+', ':'')+(local||heard);grow();
      refine(heard,ta.value);
    };
    try{rec.start();on=true;btn.setAttribute('aria-pressed','true');btn.setAttribute('aria-label','Spracheingabe beenden');ta.classList.add('listening');say('Ich höre zu … sag einfach, was du gegessen hast. Zum Beenden nochmal aufs Mikrofon tippen.');}
    catch(e){stop();say('Die Spracheingabe konnte nicht starten.',true);}
  });
})();

/* ---------- Konto-Seite ---------- */""")
