# Wird von make_web.py nach web_premium.py ausgeführt: Verbesserungsvorschläge und Premium-Vorschau für Admins.

# ---------- Symbole ----------
rep(r"""  coffee:'""", r"""  bulb:'<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
  coffee:'""")

# ---------- Kopfzeile: Vorschlag-Knopf ----------
rep(r"""<button type="button" class="chip" id="store" data-goto="konto" aria-label="Mein Konto"><span class="dot"></span><span id="storeTxt">Verbinde …</span></button>""",
r"""<div class="topbtns"><button type="button" class="chip fbchip" id="fbOpen" aria-label="Verbesserung vorschlagen"><span data-ic="bulb"></span><span>Vorschlag</span></button><button type="button" class="chip" id="store" data-goto="konto" aria-label="Mein Konto"><span class="dot"></span><span id="storeTxt">Verbinde …</span></button></div>""")

# ---------- Vorschlags-Fenster ----------
rep(r"""<div class="toast" id="toast" role="status">""", r"""<div class="sheet" id="fbSheet" hidden role="dialog" aria-modal="true" aria-labelledby="fbTitle">
  <div class="card sheet-card">
    <h2 id="fbTitle"><span data-ic="bulb"></span>Verbesserung vorschlagen</h2>
    <div id="fbForm">
      <p class="lead">Was fehlt dir, was stört dich, was gefällt dir? Dein Vorschlag landet direkt beim Entwickler der Fit-Waage.</p>
      <div class="seg" id="fbArt" role="group" aria-label="Art"><button type="button" data-fa="idee" aria-pressed="true"><span data-ic="bulb"></span>Idee</button><button type="button" data-fa="fehler" aria-pressed="false"><span data-ic="alert"></span>Fehler</button><button type="button" data-fa="lob" aria-pressed="false"><span data-ic="heart"></span>Lob</button></div>
      <div class="field"><label for="fbText" id="fbLabel">Deine Idee</label><div class="micbox"><textarea class="txt" id="fbText" rows="5" maxlength="2000" placeholder="z. B. Ich hätte gern eine Erinnerung zum Wiegen am Morgen."></textarea><button type="button" class="micbtn" id="fbMic" aria-pressed="false" aria-label="Vorschlag sprechen" hidden><span data-ic="mic"></span></button></div><p class="note" id="fbMicMsg" hidden></p></div>
      <p class="note" id="fbBereich"></p>
      <p class="err" id="fbErr" hidden></p>
      <div class="seg"><button type="button" class="btn" id="fbSend"><span data-ic="check"></span>Absenden</button><button type="button" class="btn ghost" id="fbCancel">Abbrechen</button></div>
    </div>
    <div id="fbDone" hidden>
      <p class="wk-msg"><span data-ic="heart"></span><span>Danke! Dein Vorschlag ist angekommen. Unter „Mein Konto“ siehst du, was daraus wird.</span></p>
      <button type="button" class="btn ghost" id="fbClose">Schließen</button>
    </div>
  </div>
</div>
<div class="toast" id="toast" role="status">""")

# ---------- Konto: eigene Vorschläge, Premium-Vorschau, Admin-Liste ----------
rep(r"""    <section class="card">
      <h2><span data-ic="list"></span>Daten sichern und übernehmen</h2>""", r"""    <section class="card" id="kMyFb">
      <h2><span data-ic="bulb"></span>Meine Vorschläge</h2>
      <ul class="hist" id="kMyFbList"></ul>
      <button type="button" class="btn ghost" id="kFbNew"><span data-ic="plus"></span>Neuen Vorschlag schreiben</button>
    </section>
    <section class="card">
      <h2><span data-ic="list"></span>Daten sichern und übernehmen</h2>""")
rep(r"""      <button type="button" class="btn ghost" id="kAdmReload"><span data-ic="trend"></span>Liste neu laden</button>
    </section>""", r"""      <button type="button" class="btn ghost" id="kAdmReload"><span data-ic="trend"></span>Liste neu laden</button>
    </section>
    <section class="card" id="kAdmFb" hidden>
      <h2><span data-ic="bulb"></span>Admin: Vorschläge <span class="badge-s sun" id="kAdmFbCount" hidden></span></h2>
      <div class="seg" id="kAdmFbFilter"><button type="button" data-ff="offen" aria-pressed="true">Offen</button><button type="button" data-ff="alle" aria-pressed="false">Alle</button></div>
      <ul class="hist" id="kAdmFbList"></ul>
      <p class="note" id="kAdmFbNote"></p>
    </section>
    <section class="card" id="kPremPrev" hidden>
      <h2><span data-ic="crown"></span>Admin: Ansicht testen</h2>
      <label class="check"><input type="checkbox" id="kNoPrem"><span>App ohne Premium anzeigen</span></label>
      <p class="note">Nur für dich und nur auf diesem Gerät. So siehst du die App wie jemand ohne Premium. Dein Premium bleibt bestehen, ausschalten stellt alles wieder her.</p>
    </section>""")

rep(r""".prem-row{""", r""".topbtns{display:flex;gap:8px;flex-wrap:wrap;align-items:center;min-width:0}
.fbchip{color:var(--sun-ink);border-color:var(--sun);background:var(--sun-soft)}
.fbchip .ic{width:16px;height:16px}
.sheet{position:fixed;inset:0;z-index:20;background:rgba(10,20,16,.55);display:flex;align-items:flex-end;justify-content:center;padding:16px;padding-bottom:calc(16px + env(safe-area-inset-bottom,0px))}
.sheet-card{width:100%;max-width:520px;max-height:calc(100vh - 32px);overflow:auto}
@media (min-width:640px){.sheet{align-items:center}}
.fbrow{display:flex;flex-direction:column;gap:8px;padding:12px 2px;border-top:1px solid var(--line)}
.fbrow:first-child{border-top:0}
.fbrow .t{white-space:pre-wrap;overflow-wrap:anywhere}
.fbrow .meta{color:var(--muted);font-size:.85rem}
.fbrow .ans{padding:8px 10px;border-radius:10px;background:var(--go-soft);font-size:.92rem}
.fbrow .seg button{min-height:38px;font-size:.88rem;padding:0 10px}
.st{display:inline-block;padding:1px 8px;border-radius:999px;font:700 .74rem var(--font-body);background:var(--surface-2);color:var(--muted)}
.st.geplant{background:var(--sun-soft);color:var(--sun-ink)}
.st.erledigt{background:var(--go-soft);color:var(--go)}
.st.abgelehnt{background:var(--surface-2);color:var(--muted);text-decoration:line-through}
.prem-row{""")

rep(r"""/* ---------- Konto-Seite ---------- */""", r"""/* ---------- Premium-Vorschau für Admins ---------- */
var noPremPreview=false;
try{noPremPreview=localStorage.getItem('fit-waage-ohne-premium')==='1';}catch(e){}

/* ---------- Verbesserungsvorschläge ---------- */
const FB_ART={idee:{l:'Idee',i:'bulb',ph:'z. B. Ich hätte gern eine Erinnerung zum Wiegen am Morgen.',lab:'Deine Idee'},fehler:{l:'Fehler',i:'alert',ph:'Was ist passiert? Wo genau, und was hast du erwartet?',lab:'Was funktioniert nicht?'},lob:{l:'Lob',i:'heart',ph:'Was gefällt dir besonders?',lab:'Was gefällt dir?'}};
const FB_ST={neu:'Neu',geplant:'Geplant',erledigt:'Umgesetzt',abgelehnt:'Nicht geplant'};
const TAB_L={gewicht:'Gewicht',essen:'Essen',bewegung:'Bewegung',grundumsatz:'Grundumsatz',konto:'Konto'};
var fbArt='idee',fbBusy=false,myFb=null,admFb=null,admFbFilter='offen',fbFrom='gewicht';
function setFbArt(a){fbArt=a;$('#fbArt').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.fa===a)));$('#fbText').placeholder=FB_ART[a].ph;$('#fbLabel').textContent=FB_ART[a].lab;}
function openFb(){
  if(state.mode!=='db'){toast('Melde dich an, um Vorschläge zu senden.',true);return;}
  fbMicStop();fbMicSay('');fbFrom=tab;setFbArt('idee');$('#fbText').value='';showErr('#fbErr','');
  $('#fbBereich').textContent='Bereich: '+(TAB_L[fbFrom]||fbFrom);
  $('#fbForm').hidden=false;$('#fbDone').hidden=true;$('#fbSheet').hidden=false;setTimeout(()=>$('#fbText').focus(),50);
}
function closeFb(){fbMicStop();$('#fbSheet').hidden=true;}
$('#fbOpen').addEventListener('click',openFb);
$('#kFbNew').addEventListener('click',openFb);
$('#fbCancel').addEventListener('click',closeFb);
$('#fbClose').addEventListener('click',closeFb);
$('#fbSheet').addEventListener('click',e=>{if(e.target.id==='fbSheet')closeFb();});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('#fbSheet').hidden)closeFb();});
/* Spracheingabe für Vorschläge (für alle, ohne Premium): Mikrofon antippen, sprechen, erneut antippen zum Stoppen */
var fbMicStop=()=>{},fbMicSay=()=>{};
(function(){
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition,btn=$('#fbMic'),ta=$('#fbText'),msg=$('#fbMicMsg');
  fbMicSay=(t,bad)=>{msg.textContent=t||'';msg.hidden=!t;msg.className=bad?'err':'note';};
  if(!SR)return;
  btn.hidden=false;
  let rec=null,on=false,base='',heard='';
  const cap=x=>x?x.charAt(0).toLocaleUpperCase('de-DE')+x.slice(1):x;
  const join=(a,b)=>a&&b?a.replace(/\s+$/,'')+(/[.!?]$/.test(a.trim())?' ':' ')+b:(a||b);
  const off=()=>{btn.setAttribute('aria-pressed','false');btn.setAttribute('aria-label','Vorschlag sprechen');ta.classList.remove('listening');};
  fbMicStop=()=>{if(!on)return;on=false;off();try{rec&&rec.stop();}catch(e){}fbMicSay(ta.value.trim()?'Fertig. Du kannst den Text noch ändern und dann absenden.':'');};
  const start=()=>{
    rec=new SR();rec.lang='de-DE';rec.continuous=true;rec.interimResults=true;
    rec.onresult=e=>{let fin='',tmp='';for(let i=e.resultIndex;i<e.results.length;i++){const r=e.results[i];if(r.isFinal)fin+=r[0].transcript;else tmp+=r[0].transcript;}
      if(fin){heard=join(heard,cap(fin.trim()));}
      ta.value=join(base,join(heard,tmp.trim())).slice(0,2000);ta.scrollTop=ta.scrollHeight;};
    rec.onerror=e=>{if(e.error==='not-allowed'||e.error==='service-not-allowed'){on=false;off();fbMicSay('Kein Zugriff aufs Mikrofon. Bitte im Browser erlauben.',true);}};
    rec.onend=()=>{if(on){base=join(base,heard);heard='';try{start();}catch(e){on=false;off();}}};
    rec.start();
  };
  btn.addEventListener('mousedown',e=>e.preventDefault());
  btn.addEventListener('click',()=>{
    if(on){fbMicStop();return;}
    on=true;base=ta.value.trim();heard='';
    btn.setAttribute('aria-pressed','true');btn.setAttribute('aria-label','Zuhören beenden');ta.classList.add('listening');
    fbMicSay('Ich höre zu … Sprich deinen Vorschlag. Zum Beenden das Mikrofon erneut antippen.');
    try{start();}catch(e){on=false;off();fbMicSay('Spracheingabe konnte nicht starten.',true);}
  });
})();
$('#fbArt').addEventListener('click',e=>{const b=e.target.closest('[data-fa]');if(b)setFbArt(b.dataset.fa);});
$('#fbSend').addEventListener('click',async()=>{
  fbMicStop();
  const t=$('#fbText').value.trim();
  if(t.length<3)return showErr('#fbErr','Schreib bitte ein paar Worte dazu.');
  if(fbBusy)return;fbBusy=true;$('#fbSend').disabled=true;showErr('#fbErr','');
  try{
    const {error}=await sb.from('fit_feedback').insert({art:fbArt,bereich:TAB_L[fbFrom]||fbFrom,text:t.slice(0,2000)});
    if(error)throw error;
    $('#fbForm').hidden=true;$('#fbDone').hidden=false;myFb=null;adminFbLoaded=false;render();
  }catch(x){showErr('#fbErr',/row-level security|policy/i.test((x&&x.message)||'')?'Du hast heute schon sehr viele Vorschläge geschickt. Morgen geht es weiter.':'Senden hat nicht geklappt. Bitte noch einmal versuchen.');}
  finally{fbBusy=false;$('#fbSend').disabled=false;}
});
const fbDate=v=>new Date(v).toLocaleDateString('de-DE',{day:'2-digit',month:'2-digit',year:'numeric'});
async function loadMyFb(){
  try{const {data,error}=await sb.from('fit_feedback').select('id,art,bereich,text,status,antwort,erstellt').order('erstellt',{ascending:false}).limit(50);if(error)throw error;myFb=data||[];}
  catch(e){myFb=[];}
  renderMyFb();
}
function renderMyFb(){
  const el=$('#kMyFbList');
  if(myFb===null){el.innerHTML='<li class="note">Lade …</li>';return;}
  el.innerHTML=myFb.length?myFb.map(f=>`<li class="fbrow"><span class="meta">${ic(FB_ART[f.art]?FB_ART[f.art].i:'bulb')} ${esc(FB_ART[f.art]?FB_ART[f.art].l:f.art)} · ${esc(f.bereich||'')} · ${fbDate(f.erstellt)} <span class="st ${esc(f.status)}">${esc(FB_ST[f.status]||f.status)}</span></span><span class="t">${esc(f.text)}</span>${f.antwort?`<span class="ans"><b>Antwort:</b> ${esc(f.antwort)}</span>`:''}</li>`).join('')
    :'<li class="empty">Du hast noch keine Vorschläge geschickt. Oben links beim gelben Knopf „Vorschlag“ kannst du jederzeit einen schreiben.</li>';
}
var adminFbLoaded=false,admFbConfirm=null;
async function loadAdmFb(){
  $('#kAdmFbNote').textContent='Lade …';
  try{const {data,error}=await sb.rpc('fit_admin_feedback');if(error)throw error;admFb=data||[];adminFbLoaded=true;}
  catch(e){admFb=[];$('#kAdmFbNote').textContent='Die Vorschläge konnten nicht geladen werden.';return;}
  renderAdmFb();
}
function renderAdmFb(){
  if(!admFb)return;
  const offen=admFb.filter(f=>f.status==='neu'||f.status==='geplant');
  const neu=admFb.filter(f=>f.status==='neu').length;
  $('#kAdmFbCount').hidden=!neu;$('#kAdmFbCount').textContent=neu+' neu';
  $('#kAdmFbFilter').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.ff===admFbFilter)));
  const list=admFbFilter==='offen'?offen:admFb;
  $('#kAdmFbList').innerHTML=list.length?list.map(f=>{const id=esc(f.id);
    const conf=admFbConfirm===f.id;
    return `<li class="fbrow" data-fid="${id}"><span class="meta">${ic(FB_ART[f.art]?FB_ART[f.art].i:'bulb')} <b>${esc(FB_ART[f.art]?FB_ART[f.art].l:f.art)}</b> · ${esc(f.email||'gelöschter Zugang')} · ${esc(f.bereich||'')} · ${fbDate(f.erstellt)}</span>
      <span class="t">${esc(f.text)}</span>
      <div class="seg">${Object.keys(FB_ST).map(k=>`<button type="button" data-fst="${k}" aria-pressed="${f.status===k}">${FB_ST[k]}</button>`).join('')}</div>
      <div class="field"><label for="fa-${id}">Antwort an den Nutzer (optional)</label><textarea class="txt" id="fa-${id}" rows="2" maxlength="1000">${esc(f.antwort||'')}</textarea></div>
      <div class="seg"><button type="button" class="btn ghost" data-fsave="1">${ic('check')}Antwort speichern</button>${conf?`<button type="button" class="btn danger" data-fdel-ok="1">Endgültig löschen</button><button type="button" class="btn ghost" data-fdel-no="1">Abbrechen</button>`:`<button type="button" class="btn ghost danger" data-fdel="1">${ic('trash')}Löschen</button>`}</div></li>`;}).join('')
    :`<li class="empty">${admFbFilter==='offen'?'Keine offenen Vorschläge.':'Noch keine Vorschläge.'}</li>`;
  $('#kAdmFbNote').textContent=`${admFb.length} Vorschläge insgesamt, davon ${offen.length} offen.`;
}
$('#kAdmFbFilter').addEventListener('click',e=>{const b=e.target.closest('[data-ff]');if(b){admFbFilter=b.dataset.ff;renderAdmFb();}});
$('#kAdmFbList').addEventListener('click',async e=>{
  const row=e.target.closest('[data-fid]');if(!row)return;const id=row.dataset.fid,f=(admFb||[]).find(x=>x.id===id);if(!f)return;
  const save=async(status)=>{const ant=$('#fa-'+CSS.escape(id)).value;
    const {error}=await sb.rpc('fit_admin_feedback_setzen',{p_id:id,p_status:status,p_antwort:ant});
    if(error){toast('Speichern hat nicht geklappt.',true);return;}
    f.status=status;f.antwort=ant.trim()||null;toast('Gespeichert.');renderAdmFb();};
  const st=e.target.closest('[data-fst]');if(st){save(st.dataset.fst);return;}
  if(e.target.closest('[data-fsave]')){save(f.status);return;}
  if(e.target.closest('[data-fdel]')){admFbConfirm=id;renderAdmFb();return;}
  if(e.target.closest('[data-fdel-no]')){admFbConfirm=null;renderAdmFb();return;}
  if(e.target.closest('[data-fdel-ok]')){const {error}=await sb.rpc('fit_admin_feedback_loeschen',{p_id:id});if(error){toast('Löschen hat nicht geklappt.',true);return;}admFb=admFb.filter(x=>x.id!==id);admFbConfirm=null;toast('Vorschlag gelöscht.');renderAdmFb();}
});
$('#kNoPrem').addEventListener('change',e=>{noPremPreview=e.target.checked;try{localStorage.setItem('fit-waage-ohne-premium',noPremPreview?'1':'0');}catch(x){}renderPremium();render();toast(noPremPreview?'Ansicht ohne Premium ist an.':'Premium-Ansicht ist wieder an.');});

/* ---------- Konto-Seite ---------- */""")

# Premium-Vorschau in isPremium einrechnen (nur für Admins)
rep(r"""const isPremium=()=>state.mode==='db'&&!!premiumBis&&new Date(premiumBis)>new Date();""",
    r"""const isPremium=()=>state.mode==='db'&&!!premiumBis&&new Date(premiumBis)>new Date()&&!(isAdmin&&noPremPreview);""")
# Konto rendern: eigene Vorschläge, Admin-Vorschläge, Vorschau-Schalter
rep(r"""  $('#kAdmin').hidden=!(cloud&&isAdmin);""", r"""  $('#kAdmin').hidden=!(cloud&&isAdmin);
  $('#kMyFb').hidden=!cloud;
  if(cloud&&myFb===null)loadMyFb();else renderMyFb();
  $('#kAdmFb').hidden=!(cloud&&isAdmin);
  if(cloud&&isAdmin&&!adminFbLoaded){adminFbLoaded=true;loadAdmFb();}
  $('#kPremPrev').hidden=!(cloud&&isAdmin&&premiumBis&&new Date(premiumBis)>new Date());
  $('#kNoPrem').checked=noPremPreview;""")
# Nach Admin-Erkennung Premium-Anzeige auffrischen; beim Abmelden zurücksetzen
rep(r"""  sb.rpc('is_app_admin').then(r=>{isAdmin=!!(r&&r.data);render();}).catch(()=>{});""",
    r"""  sb.rpc('is_app_admin').then(r=>{isAdmin=!!(r&&r.data);renderPremium();render();}).catch(()=>{});""")
rep(r"""me=null;isAdmin=false;adminLoaded=false;sampleFn=null;premiumBis=null;renderPremium();""",
    r"""me=null;isAdmin=false;adminLoaded=false;sampleFn=null;premiumBis=null;myFb=null;admFb=null;adminFbLoaded=false;renderPremium();""")
