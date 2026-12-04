# Baut aus der Claude-Version der Fit-Waage (index.html) die eigenständige Web-App
# mit Anmeldung über Supabase (gleiches Projekt wie der Familienplaner).
import sys, pathlib
SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
s = SRC.read_text(encoding='utf-8')
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: raise SystemExit('expected %d got %d for: %s' % (count, n, old[:90]))
    s = s.replace(old, new)

# ---------- Kopf: App-Symbol, Manifest, Supabase ----------
rep('<title>Fit-Waage</title>', '''<title>Fit-Waage</title>
<meta name="theme-color" content="#0D875B">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icon.svg">
<link rel="manifest" href="manifest.webmanifest">
<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.js"></script>''')

# ---------- CSS ----------
rep('/* Grundumsatz */', '''/* Anmeldung & Konto */
.auth{min-height:100vh;display:flex;justify-content:center;align-items:flex-start;padding:max(24px,8vh) 16px 32px}
.auth-card{width:100%;max-width:440px}
.auth .btn{width:100%}
.auth .btn.ghost{align-self:stretch}
.seg.two{display:grid;grid-template-columns:1fr 1fr}
.seg.two button{justify-content:center}
.ok{margin:0;padding:10px 12px;border-radius:12px;background:var(--go-soft);font-weight:600}
.pwbox{position:relative}
.pwbox .txt{padding-right:52px}
.eye{position:absolute;right:4px;top:50%;transform:translateY(-50%);width:44px;height:44px;border:0;border-radius:10px;background:transparent;color:var(--muted);display:grid;place-items:center;cursor:pointer}
.eye:hover,.eye[aria-pressed="true"]{color:var(--go)}
.eye:focus-visible{outline:3px solid var(--sun);outline-offset:-2px}
.eye .ic{width:24px;height:24px}
.auth-foot{display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--line);padding-top:14px}
button.chip{cursor:pointer;font-family:var(--font-body);max-width:100%}
button.chip span:last-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.btn.danger{background:var(--danger);color:#fff}
.btn.ghost.danger{background:var(--surface-2);color:var(--danger)}
.scroll{overflow-x:auto}
.adm{width:100%;border-collapse:collapse;font-size:.9rem;font-variant-numeric:tabular-nums}
.adm th,.adm td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);white-space:nowrap}
.adm th{font-size:.74rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.adm td.n,.adm th.n{text-align:right}
.urow{display:flex;flex-direction:column;gap:8px;padding:12px 2px;border-top:1px solid var(--line)}
.urow:first-child{border-top:0}
.urow b{overflow-wrap:anywhere}
.urow .meta{color:var(--muted);font-size:.86rem}
.urow .acts{display:flex;flex-wrap:wrap;gap:6px}
.urow .acts .btn{min-height:40px;font-size:.92rem;padding:0 12px}
.badge-s{display:inline-block;margin-left:6px;padding:1px 8px;border-radius:999px;font:700 .74rem var(--font-body);vertical-align:2px}
.badge-s.red{background:var(--danger);color:#fff}
.badge-s.green{background:var(--go-soft);color:var(--go)}
.badge-s.sun{background:var(--sun-soft);color:var(--sun-ink)}
.confirm{padding:10px 12px;border-radius:12px;background:var(--sun-soft);display:flex;flex-direction:column;gap:8px}
/* Grundumsatz */''')

# ---------- Anmeldebildschirm + Konto-Knopf ----------
rep('<body>\n<div class="wrap">', '''<body>
<div class="auth" id="auth" hidden>
  <form class="card auth-card" id="authForm" novalidate>
    <div class="brand"><div class="brand-mark" data-ic="dumbbell"></div><div><h1>Fit-Waage</h1><small>Gewicht, Essen und Bewegung an einem Ort.</small></div></div>
    <div class="seg two" id="authSeg" role="group" aria-label="Anmelden oder registrieren"><button type="button" data-am="login">Anmelden</button><button type="button" data-am="signup">Registrieren</button></div>
    <h2 id="authTitle" hidden></h2>
    <p class="lead" id="authLead"></p>
    <div class="field" id="aMailBox"><label for="aMail">E-Mail</label><input class="txt" id="aMail" type="email" inputmode="email" autocomplete="username"></div>
    <div class="field" id="aPwBox"><label for="aPw" id="aPwLbl">Passwort</label><div class="pwbox"><input class="txt" id="aPw" type="password" autocomplete="current-password"><button type="button" class="eye" data-eye="aPw" aria-label="Passwort anzeigen" aria-pressed="false"></button></div></div>
    <div class="field" id="aPw2Box"><label for="aPw2">Passwort wiederholen</label><div class="pwbox"><input class="txt" id="aPw2" type="password" autocomplete="new-password"><button type="button" class="eye" data-eye="aPw2" aria-label="Passwort anzeigen" aria-pressed="false"></button></div></div>
    <p class="err" id="authErr" role="alert" hidden></p>
    <p class="ok" id="authInfo" role="status" hidden></p>
    <button class="btn" type="submit" id="authBtn">Anmelden</button>
    <button class="btn ghost" type="button" id="authForgot">Passwort vergessen?</button>
    <button class="btn ghost" type="button" id="authBack">Zurück zum Anmelden</button>
    <div class="auth-foot" id="authFoot">
      <button class="btn ghost" type="button" id="authLocal">Ohne Konto ausprobieren</button>
      <p class="note">Ohne Konto bleiben die Daten nur in diesem Browser. Du kannst sie später in ein Konto übernehmen.</p>
    </div>
  </form>
</div>
<div class="wrap" id="app" hidden>''')
rep('<span class="chip" id="store"><span class="dot"></span><span id="storeTxt">Verbinde …</span></span>',
    '<button type="button" class="chip" id="store" data-goto="konto" aria-label="Mein Konto"><span class="dot"></span><span id="storeTxt">Verbinde …</span></button>')

# ---------- Konto-Seite ----------
rep('''</div>
<div class="toast" id="toast"''', '''
  <!-- ================= KONTO ================= -->
  <div class="tabp" id="tab-konto" hidden>
    <section class="card">
      <h2><span data-ic="heart"></span>Mein Konto</h2>
      <p class="lead" id="kWho"></p>
      <div class="seg" id="kCloud"><button type="button" class="btn ghost" id="kPw"><span data-ic="edit"></span>Passwort ändern</button><button type="button" class="btn ghost" id="kOut"><span data-ic="chevR"></span>Abmelden</button></div>
      <div class="seg" id="kLocal" hidden><button type="button" class="btn" id="kLogin"><span data-ic="plus"></span>Anmelden oder registrieren</button></div>
      <button type="button" class="btn ghost" data-goto="gewicht"><span data-ic="chevL"></span>Zurück zur Waage</button>
    </section>
    <section class="card">
      <h2><span data-ic="list"></span>Daten sichern und übernehmen</h2>
      <p class="lead">Lade deine Daten als Datei herunter oder übernimm eine Datei, zum Beispiel aus der Fit-Waage in Claude. Gleiche Einträge werden dabei überschrieben, alles andere bleibt.</p>
      <div class="seg"><button type="button" class="btn ghost" id="kExport"><span data-ic="check"></span>Daten herunterladen</button><label class="btn ghost" for="kImport"><span data-ic="plus"></span>Datei übernehmen</label><input type="file" id="kImport" accept="application/json,.json" hidden></div>
      <button type="button" class="btn ghost" id="kLocalImport" hidden><span data-ic="plus"></span>Daten aus diesem Browser übernehmen</button>
      <p class="note" id="kImpNote"></p>
    </section>
    <section class="card">
      <h2><span data-ic="trash"></span>Alle Daten löschen</h2>
      <p class="lead">Löscht Messungen, Essen, Training und Einstellungen. Der Zugang selbst bleibt bestehen.</p>
      <button type="button" class="btn ghost danger" id="kWipe"><span data-ic="trash"></span>Alle Fit-Daten löschen</button>
    </section>
    <section class="card" id="kAdmin" hidden>
      <h2><span data-ic="medal"></span>Admin: Benutzerverwaltung</h2>
      <p class="lead">Alle Zugänge von Fit-Waage und Familienplaner. Sperren, Passwort-Mail und Löschen gelten für beide Apps, weil sie dieselben Zugänge nutzen. Gesundheitsdaten siehst du hier nicht, nur die Anzahl der Einträge.</p>
      <div class="fields"><div class="field"><label for="kAdmQ">Suchen</label><input class="txt" id="kAdmQ" placeholder="E-Mail" autocomplete="off"></div>
        <div class="field"><span class="flabel">Zeigen</span><div class="seg" id="kAdmFilter"><button type="button" data-af="fit" aria-pressed="true">Fit-Waage</button><button type="button" data-af="alle" aria-pressed="false">Alle</button></div></div></div>
      <ul class="hist" id="kAdmRows"></ul>
      <p class="note" id="kAdmNote"></p>
      <button type="button" class="btn ghost" id="kAdmReload"><span data-ic="trend"></span>Liste neu laden</button>
    </section>
  </div>
</div>
<div class="toast" id="toast"''')

# ---------- Speicher: Supabase statt Claude-Datenbank ----------
a = s.index('/* ---------- Speicher: Konto (db) oder Browser ---------- */')
b = s.index('/* ---------- Gewicht: Berechnungen ---------- */')
s = s[:a] + r'''/* ---------- Anmeldung & Speicher (Supabase, wie im Familienplaner) ---------- */
const SUPABASE_URL='https://bwndvlljbrnhvckhjpqc.supabase.co';
const SUPABASE_KEY='sb_publishable_aF5tnlL8kWn6H8UXVvYVHg_USb7r-ju';
const AI_URL=SUPABASE_URL+'/functions/v1/fit-ki';
const COLS=['entries','profile','settings','meals','activities','analysis','meta'];
const HASH_AUTH=/access_token=|error_description=|type=recovery/.test(location.hash);
const authHashErr=(()=>{const m=/error_description=([^&]+)/.exec(location.hash);return m?decodeURIComponent(m[1].replace(/\+/g,' ')):'';})();
const sb=window.supabase?window.supabase.createClient(SUPABASE_URL,SUPABASE_KEY,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true}}):null;
const LKEY='fit-waage-v2',MKEY='fit-waage-modus';
const lsGet=k=>{try{return localStorage.getItem(k);}catch(e){return null;}};
const lsSet=(k,v)=>{try{v==null?localStorage.removeItem(k):localStorage.setItem(k,v);}catch(e){}};
let me=null,isAdmin=false,lastLoad=0,recovery=false,adminLoaded=false;

function resetState(){state.entries=[];state.goal=null;state.settings=null;state.sports=[];state.meals=[];state.acts=[];state.analysis={};state.meta=null;}
function applyDoc(col,id,data){
  if(col==='entries'){const e=clean(data);state.entries=state.entries.filter(x=>x.date!==id);if(e)state.entries=sortE(state.entries.concat(e));}
  else if(col==='profile')state.goal=cleanGoal(data);
  else if(col==='settings'){if(id==='sports')state.sports=(data.list||[]).map(cleanSport).filter(Boolean);else state.settings={...data};}
  else if(col==='meals'){const m=cleanMeal(id,data);state.meals=state.meals.filter(x=>x.id!==id);if(m)state.meals.push(m);}
  else if(col==='activities'){const x=cleanAct(id,data);state.acts=state.acts.filter(y=>y.id!==id);if(x)state.acts.push(x);}
  else if(col==='analysis')state.analysis[id]=data;
  else if(col==='meta')state.meta=data;
}
function removeDoc(col,id){
  if(col==='entries')state.entries=state.entries.filter(x=>x.date!==id);
  else if(col==='meals')state.meals=state.meals.filter(x=>x.id!==id);
  else if(col==='activities')state.acts=state.acts.filter(x=>x.id!==id);
  else if(col==='analysis')delete state.analysis[id];
}
function readLocal(){
  try{const raw=lsGet(LKEY)||lsGet('fit-waage-v1');return raw?JSON.parse(raw):null;}catch(e){return null;}
}
function useLocal(){
  me=null;state.mode='local';resetState();
  const o=readLocal();
  if(o){state.entries=sortE((o.entries||[]).map(clean).filter(Boolean));state.goal=cleanGoal(o.goal);
    state.settings=o.settings||null;state.sports=(o.sports||[]).map(cleanSport).filter(Boolean);state.meals=(o.meals||[]).map(m=>cleanMeal(m.id,m)).filter(Boolean);
    state.acts=(o.acts||[]).map(a=>cleanAct(a.id,a)).filter(Boolean);state.analysis=o.analysis||{};}
  showApp();
}
function persistLocal(){if(state.mode!=='local')return;lsSet(LKEY,JSON.stringify({entries:state.entries,goal:state.goal,settings:state.settings,sports:state.sports,meals:state.meals,acts:state.acts,analysis:state.analysis}));}
async function loadAll(){
  const rows=[];
  for(let from=0;;from+=1000){
    const {data,error}=await sb.from('fit_docs').select('col,id,data').order('col').order('id').range(from,from+999);
    if(error)throw error;rows.push(...data);if(data.length<1000)break;
  }
  resetState();
  rows.forEach(r=>{if(COLS.includes(r.col)&&r.data&&typeof r.data==='object')applyDoc(r.col,r.id,r.data);});
  lastLoad=Date.now();render();
}
async function startCloud(user){
  if(state.mode==='db'&&me&&me.id===user.id)return;
  me=user;state.mode='db';resetState();showApp();
  try{await loadAll();}catch(e){toast('Deine Daten konnten nicht geladen werden. Bitte Internet prüfen und die Seite neu laden.',true);return;}
  if(lsGet(MKEY)==='lokal')lsSet(MKEY,null);
  if(!state.meta)putDoc('meta','start',{seit:new Date().toISOString()}).catch(()=>{});
  setupAI();
  sb.rpc('is_app_admin').then(r=>{isAdmin=!!(r&&r.data);render();}).catch(()=>{});
}
async function putDoc(col,id,data){
  applyDoc(col,id,data);render();
  if(state.mode==='db'){
    const {error}=await sb.from('fit_docs').upsert({user_id:me.id,col,id,data,updated_at:new Date().toISOString()},{onConflict:'user_id,col,id'});
    if(error){loadAll().catch(()=>{});throw error;}
  }else persistLocal();
  render();
}
async function delDoc(col,id){
  removeDoc(col,id);
  if(state.mode==='db'){
    const {error}=await sb.from('fit_docs').delete().eq('user_id',me.id).eq('col',col).eq('id',id);
    if(error){loadAll().catch(()=>{});throw error;}
  }else persistLocal();
  render();
}
function loadAnalysis(){}
document.addEventListener('visibilitychange',()=>{
  if(document.visibilityState==='visible'&&state.mode==='db'&&Date.now()-lastLoad>60000&&!setDirty&&!editId&&!aiBusy)loadAll().catch(()=>{});
});

/* ---------- KI (Claude über die Supabase-Funktion fit-ki, optional) ---------- */
async function aiCall(body){
  const {data}=await sb.auth.getSession();const tok=data&&data.session&&data.session.access_token;
  if(!tok)throw{code:'session_expired'};
  let res;
  try{res=await fetch(AI_URL,{method:'POST',headers:{'Content-Type':'application/json',apikey:SUPABASE_KEY,Authorization:'Bearer '+tok},body:JSON.stringify(body)});}
  catch(e){throw{code:'upstream_error'};}
  if(res.status===429)throw{code:'rate_limited'};
  if(res.status===404||res.status===503)throw{code:'not_declared'};
  if(!res.ok)throw{code:'upstream_error'};
  return res.json();
}
function looseJSON(t){
  const tryP=x=>{try{return JSON.parse(x);}catch(e){return undefined;}};
  let v=tryP(t);if(v!==undefined)return v;
  const f=/```(?:json)?\s*([\s\S]*?)```/.exec(t);if(f){v=tryP(f[1]);if(v!==undefined)return v;}
  const a=t.search(/[\[{]/),b=Math.max(t.lastIndexOf('}'),t.lastIndexOf(']'));
  if(a>=0&&b>a){v=tryP(t.slice(a,b+1));if(v!==undefined)return v;}
  throw{code:'invalid_json'};
}
const AI={json:async(prompt,opt)=>{const r=await aiCall({prompt,tier:opt&&opt.modelTier==='quick'?'quick':'default'});return looseJSON(String(r&&r.text||''));}};
async function setupAI(){
  try{const r=await aiCall({ping:true});sampleFn=r&&r.ok?AI:null;}catch(e){sampleFn=null;}
  render();
}

/* ---------- Anmeldebildschirm ---------- */
let amode='login';
function setEye(b,show){const inp=$('#'+b.dataset.eye);inp.type=show?'text':'password';b.setAttribute('aria-pressed',String(show));b.setAttribute('aria-label',show?'Passwort verbergen':'Passwort anzeigen');b.innerHTML=ic(show?'eyeoff':'eye');}
document.querySelectorAll('[data-eye]').forEach(b=>{setEye(b,false);b.addEventListener('click',()=>{setEye(b,b.getAttribute('aria-pressed')!=='true');$('#'+b.dataset.eye).focus();});});
function setAuthMode(m){
  amode=m;showErr('#authErr','');$('#authInfo').hidden=true;
  document.querySelectorAll('[data-eye]').forEach(b=>setEye(b,false));
  const tabsMode=m==='login'||m==='signup';
  $('#authSeg').hidden=!tabsMode;
  $('#authSeg').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.am===m)));
  const T={login:['Anmelden','Einmal anmelden, danach bleibt dieses Gerät angemeldet.'],
    signup:['Zugang anlegen','Leg dir mit E-Mail und Passwort einen Zugang an. Deine Daten siehst nur du.'],
    reset:['Passwort vergessen','Gib deine E-Mail ein. Du bekommst einen Link, mit dem du ein neues Passwort festlegst.'],
    newpw:['Neues Passwort','Leg jetzt dein neues Passwort fest.']}[m];
  $('#authTitle').hidden=tabsMode;$('#authTitle').textContent=T[0];$('#authLead').textContent=T[1];
  $('#aMailBox').hidden=m==='newpw';$('#aPwBox').hidden=m==='reset';$('#aPw2Box').hidden=!(m==='signup'||m==='newpw');
  $('#aPwLbl').textContent=m==='login'?'Passwort':'Passwort (mindestens 8 Zeichen)';
  $('#aPw').setAttribute('autocomplete',m==='login'?'current-password':'new-password');
  $('#authBtn').textContent={login:'Anmelden',signup:'Zugang anlegen',reset:'Link schicken',newpw:'Passwort speichern'}[m];
  $('#authForgot').hidden=m!=='login';$('#authBack').hidden=m!=='reset';$('#authFoot').hidden=!tabsMode;
}
function showAuth(m){$('#app').hidden=true;$('#auth').hidden=false;setAuthMode(m||'login');}
function showApp(){$('#auth').hidden=true;$('#app').hidden=false;go(tab,false);}
function authInfo(t){const el=$('#authInfo');el.textContent=t;el.hidden=!t;}
$('#authSeg').addEventListener('click',e=>{const b=e.target.closest('[data-am]');if(b)setAuthMode(b.dataset.am);});
$('#authForgot').addEventListener('click',()=>setAuthMode('reset'));
$('#authBack').addEventListener('click',()=>setAuthMode('login'));
$('#authLocal').addEventListener('click',()=>{lsSet(MKEY,'lokal');useLocal();});
$('#authForm').addEventListener('submit',async ev=>{
  ev.preventDefault();showErr('#authErr','');authInfo('');
  if(!sb)return showErr('#authErr','Die Anmeldung konnte nicht geladen werden. Bitte Internet prüfen und die Seite neu laden.');
  const m=amode,mail=$('#aMail').value.trim(),pw=$('#aPw').value,pw2=$('#aPw2').value;
  if(m!=='newpw'&&!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(mail))return showErr('#authErr','Bitte eine gültige E-Mail-Adresse eingeben.');
  if((m==='signup'||m==='newpw')&&pw.length<8)return showErr('#authErr','Das Passwort braucht mindestens 8 Zeichen.');
  if((m==='signup'||m==='newpw')&&pw!==pw2)return showErr('#authErr','Die beiden Passwörter sind nicht gleich.');
  if(m==='login'&&!pw)return showErr('#authErr','Bitte dein Passwort eingeben.');
  const btn=$('#authBtn'),old=btn.textContent;btn.disabled=true;btn.textContent='Einen Moment …';
  const back=location.origin+location.pathname;
  try{
    if(m==='login'){
      const {data,error}=await sb.auth.signInWithPassword({email:mail,password:pw});
      if(error)showErr('#authErr',/confirm/i.test(error.message)?'Bitte zuerst den Link in der Bestätigungs-Mail antippen.':'Anmeldung fehlgeschlagen. E-Mail und Passwort prüfen.');
      else if(data&&data.user){$('#aPw').value='';startCloud(data.user);}
    }else if(m==='signup'){
      const {data,error}=await sb.auth.signUp({email:mail,password:pw,options:{emailRedirectTo:back}});
      if(error)showErr('#authErr',/registered|exists/i.test(error.message)?'Mit dieser E-Mail gibt es schon einen Zugang. Bitte anmelden.':/signups? not allowed|disabled/i.test(error.message)?'Registrieren ist gerade ausgeschaltet.':'Registrieren hat nicht geklappt: '+error.message);
      else if(data&&data.user&&Array.isArray(data.user.identities)&&data.user.identities.length===0){setAuthMode('login');$('#aMail').value=mail;showErr('#authErr','Mit '+mail+' gibt es schon einen Zugang. Melde dich mit deinem Passwort an. Weißt du es nicht mehr, tippe auf „Passwort vergessen?“.');}
      else if(data&&data.session)startCloud(data.session.user);
      else authInfo('Fast geschafft: Wir haben dir eine E-Mail an '+mail+' geschickt. Tippe auf den Link darin, dann geht es hier weiter.');
    }else if(m==='reset'){
      const {error}=await sb.auth.resetPasswordForEmail(mail,{redirectTo:back});
      if(error)showErr('#authErr',/after \d+ seconds|security purposes/i.test(error.message)?'Aus Sicherheitsgründen geht das nur einmal pro Minute. Bitte kurz warten und noch einmal tippen.':/rate limit/i.test(error.message)?'Es wurden gerade zu viele Mails verschickt. Bitte in einer Stunde noch einmal versuchen.':/sending|smtp|mail/i.test(error.message)?'Die Mail konnte nicht verschickt werden (Mailversand gestört). Fehler: '+error.message:'Das hat nicht geklappt: '+error.message);
      else authInfo('Wenn es zu '+mail+' einen Zugang gibt, kommt gleich eine E-Mail mit einem Link zum neuen Passwort.');
    }else if(m==='newpw'){
      const {data,error}=await sb.auth.updateUser({password:pw});
      if(error)showErr('#authErr','Das neue Passwort konnte nicht gespeichert werden. Bitte den Link aus der E-Mail noch einmal öffnen.');
      else{recovery=false;toast('Neues Passwort gespeichert.');startCloud(data.user);}
    }
  }catch(x){showErr('#authErr','Keine Verbindung. Bitte Internet prüfen.');}
  btn.disabled=false;btn.textContent=old;
});

/* ---------- Konto-Seite ---------- */
function renderKonto(){
  const cloud=state.mode==='db';
  $('#kWho').textContent=cloud?`Angemeldet als ${me&&me.email||''}. Deine Daten liegen geschützt in deinem Konto und sind auf allen Geräten gleich.`:'Du nutzt die Fit-Waage ohne Konto. Die Daten liegen nur in diesem Browser. Mit einem Konto hast du sie auf allen Geräten.';
  $('#kCloud').hidden=!cloud;$('#kLocal').hidden=cloud;
  const lo=readLocal();
  $('#kLocalImport').hidden=!(cloud&&lo&&((lo.entries||[]).length||(lo.meals||[]).length||(lo.acts||[]).length));
  $('#kAdmin').hidden=!(cloud&&isAdmin);
  if(cloud&&isAdmin&&!adminLoaded){adminLoaded=true;loadAdmin();}
}
let admUsers=[],admFit={},admFilter='fit',admConfirm=null,admBusy=false;
async function loadAdmin(){
  $('#kAdmNote').textContent='Lade …';
  try{
    const [u,f]=await Promise.all([sb.rpc('admin_users'),sb.rpc('fit_admin_nutzer')]);
    if(u.error)throw u.error;
    admUsers=u.data||[];admFit={};
    ((f&&f.data)||[]).forEach(x=>{admFit[String(x.email||'').toLowerCase()]=x;});
    renderAdmin();
  }catch(e){adminLoaded=false;$('#kAdmNote').textContent=/not_app_admin/.test((e&&e.message)||'')?'Dieser Zugang hat keine Admin-Rechte.':'Die Liste konnte nicht geladen werden.';}
}
function renderAdmin(){
  const d=(v,t)=>v?new Date(v).toLocaleDateString('de-DE',{day:'2-digit',month:'2-digit',year:'numeric'})+(t?' '+new Date(v).toLocaleTimeString('de-DE',{hour:'2-digit',minute:'2-digit'}):''):'–';
  const q=$('#kAdmQ').value.trim().toLowerCase();
  $('#kAdmFilter').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.af===admFilter)));
  const list=admUsers.filter(u=>(!q||String(u.email||'').toLowerCase().includes(q))&&(admFilter==='alle'||admFit[String(u.email||'').toLowerCase()]))
    .sort((a,b)=>new Date(b.created_at)-new Date(a.created_at));
  $('#kAdmRows').innerHTML=list.map(u=>{
    const fit=admFit[String(u.email||'').toLowerCase()],id=esc(u.id);
    const badges=(u.ich?'<span class="badge-s green">du</span>':'')+(u.gesperrt?'<span class="badge-s red">gesperrt</span>':'')+(fit?'<span class="badge-s green">Fit-Waage</span>':'')+(u.email_confirmed_at?'':'<span class="badge-s sun">E-Mail unbestätigt</span>');
    const meta=`registriert ${d(u.created_at)} · zuletzt angemeldet ${d(u.last_sign_in_at,true)}`+(u.familie?` · Familie ${esc(u.familie)}`:'')
      +(fit?` · ${+fit.messungen||0} Messungen, ${+fit.mahlzeiten||0} Essen, ${+fit.einheiten||0} Trainings · zuletzt aktiv ${d(fit.zuletzt_aktiv)}`:'');
    let acts;
    if(u.ich)acts='<span class="meta">Das ist dein eigener Zugang.</span>';
    else if(admConfirm&&admConfirm.id===u.id)acts=`<div class="confirm"><span>${admConfirm.kind==='del'?`<b>${esc(u.email)} endgültig löschen?</b> Der Zugang verschwindet aus beiden Apps, die Fit-Daten dieses Zugangs werden mitgelöscht.`:`<b>${esc(u.email)} sperren?</b> Anmelden geht dann in beiden Apps nicht mehr, angemeldete Geräte fliegen raus. Entsperren geht jederzeit.`}</span>
      <div class="acts"><button type="button" class="btn danger" data-adm="${admConfirm.kind==='del'?'del-ok':'ban-ok'}" data-uid="${id}" ${admBusy?'disabled':''}>${admConfirm.kind==='del'?'Endgültig löschen':'Sperren'}</button><button type="button" class="btn ghost" data-adm="cancel">Abbrechen</button></div></div>`;
    else acts=`<div class="acts"><button type="button" class="btn ghost" data-adm="pw" data-uid="${id}" ${admBusy?'disabled':''}>${ic('edit')}Passwort-Mail senden</button>`
      +(u.gesperrt?`<button type="button" class="btn ghost" data-adm="unban" data-uid="${id}" ${admBusy?'disabled':''}>${ic('check')}Entsperren</button>`:`<button type="button" class="btn ghost" data-adm="ban" data-uid="${id}">${ic('alert')}Sperren</button>`)
      +`<button type="button" class="btn ghost danger" data-adm="del" data-uid="${id}">${ic('trash')}Löschen</button></div>`;
    return `<li class="urow"><b>${esc(u.email)}${badges}</b><span class="meta">${meta}</span>${acts}</li>`;
  }).join('')||'<li class="empty">Keine passenden Zugänge.</li>';
  const fitN=admUsers.filter(u=>admFit[String(u.email||'').toLowerCase()]).length;
  $('#kAdmNote').textContent=`${admUsers.length} Zugänge insgesamt, davon ${fitN} mit Fit-Waage-Daten.`;
}
$('#kAdmQ').addEventListener('input',renderAdmin);
$('#kAdmFilter').addEventListener('click',e=>{const b=e.target.closest('[data-af]');if(b){admFilter=b.dataset.af;renderAdmin();}});
$('#kAdmReload').addEventListener('click',()=>{admConfirm=null;loadAdmin();});
$('#kAdmRows').addEventListener('click',async e=>{
  const b=e.target.closest('[data-adm]');if(!b||admBusy)return;
  const k=b.dataset.adm,u=admUsers.find(x=>x.id===b.dataset.uid);
  if(k==='cancel'){admConfirm=null;return renderAdmin();}
  if(!u)return;
  if(k==='ban'||k==='del'){admConfirm={id:u.id,kind:k};return renderAdmin();}
  const run=async(fn,ok)=>{admBusy=true;renderAdmin();try{await fn();toast(ok);admConfirm=null;await loadAdmin();}catch(x){const m=(x&&x.message)||'';toast(/not_self/.test(m)?'Das geht nicht mit deinem eigenen Zugang.':/not_app_admin/.test(m)?'Dieser Zugang hat keine Admin-Rechte.':'Das hat nicht geklappt: '+m,true);}admBusy=false;renderAdmin();};
  const rpc=async(fn,args)=>{const r=await sb.rpc(fn,args);if(r.error)throw r.error;};
  if(k==='pw')run(async()=>{const {error}=await sb.auth.resetPasswordForEmail(u.email,{redirectTo:location.origin+location.pathname});if(error)throw error;},'Mail zum neuen Passwort an '+u.email+' geschickt.');
  if(k==='unban')run(()=>rpc('admin_ban_user',{uid:u.id,sperren:false}),u.email+' ist entsperrt.');
  if(k==='ban-ok')run(()=>rpc('admin_ban_user',{uid:u.id,sperren:true}),u.email+' ist gesperrt.');
  if(k==='del-ok')run(()=>rpc('admin_delete_user',{uid:u.id}),u.email+' wurde gelöscht.');
});
$('#kOut').addEventListener('click',async()=>{try{await sb.auth.signOut();}catch(e){}me=null;isAdmin=false;adminLoaded=false;sampleFn=null;state.mode='loading';resetState();showAuth('login');});
$('#kLogin').addEventListener('click',()=>{lsSet(MKEY,null);showAuth('signup');});
$('#kPw').addEventListener('click',async()=>{
  try{const {error}=await sb.auth.resetPasswordForEmail(me.email,{redirectTo:location.origin+location.pathname});if(error)throw error;toast('Wir haben dir einen Link zum neuen Passwort geschickt.');}
  catch(e){toast('Das hat nicht geklappt. Bitte später noch einmal versuchen.',true);}
});
function exportDocs(){
  const docs=[];
  state.entries.forEach(e=>docs.push({col:'entries',id:e.date,data:e}));
  if(state.goal)docs.push({col:'profile',id:'main',data:state.goal});
  if(state.settings)docs.push({col:'settings',id:'body',data:state.settings});
  if(state.sports.length)docs.push({col:'settings',id:'sports',data:{list:state.sports.map(({k,l,i,met})=>({k,l,i,met}))}});
  state.meals.forEach(m=>{const {id,...d}=m;docs.push({col:'meals',id,data:d});});
  state.acts.forEach(a=>{const {id,...d}=a;docs.push({col:'activities',id,data:d});});
  Object.entries(state.analysis).forEach(([id,d])=>{if(d)docs.push({col:'analysis',id,data:d});});
  return docs;
}
$('#kExport').addEventListener('click',()=>{
  const blob=new Blob([JSON.stringify({app:'fit-waage',version:1,exportiert:new Date().toISOString(),docs:exportDocs()},null,1)],{type:'application/json'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='fit-waage-'+todayISO()+'.json';document.body.appendChild(a);a.click();
  setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove();},1000);
});
async function importDocs(docs){
  const ok=(Array.isArray(docs)?docs:[]).filter(d=>d&&COLS.includes(d.col)&&d.col!=='meta'&&typeof d.id==='string'&&d.id.length>0&&d.id.length<=80&&d.data&&typeof d.data==='object'&&!Array.isArray(d.data));
  if(!ok.length)throw new Error('leer');
  if(state.mode==='db'){
    const now=new Date().toISOString();
    for(let i=0;i<ok.length;i+=400){
      const rows=ok.slice(i,i+400).map(d=>({user_id:me.id,col:d.col,id:d.id,data:d.data,updated_at:now}));
      const {error}=await sb.from('fit_docs').upsert(rows,{onConflict:'user_id,col,id'});if(error)throw error;
    }
    await loadAll();
  }else{ok.forEach(d=>applyDoc(d.col,d.id,d.data));persistLocal();render();}
  return ok.length;
}
$('#kImport').addEventListener('change',async e=>{
  const f=e.target.files&&e.target.files[0];e.target.value='';if(!f)return;
  const note=$('#kImpNote');note.textContent='Übernehme …';
  try{const o=JSON.parse(await f.text());const n=await importDocs(o.docs);note.textContent=`${n} Einträge übernommen.`;toast('Daten übernommen. Willkommen zurück!');}
  catch(x){note.textContent='Diese Datei konnte nicht übernommen werden. Bitte eine Datei aus der Fit-Waage wählen.';}
});
$('#kLocalImport').addEventListener('click',async()=>{
  const o=readLocal();if(!o)return;const note=$('#kImpNote');note.textContent='Übernehme …';
  const docs=[];
  (o.entries||[]).forEach(e=>{const c=clean(e);if(c)docs.push({col:'entries',id:c.date,data:c});});
  if(o.goal)docs.push({col:'profile',id:'main',data:o.goal});
  if(o.settings)docs.push({col:'settings',id:'body',data:o.settings});
  if((o.sports||[]).length)docs.push({col:'settings',id:'sports',data:{list:o.sports}});
  (o.meals||[]).forEach(m=>{if(m&&m.id){const {id,...d}=m;docs.push({col:'meals',id,data:d});}});
  (o.acts||[]).forEach(a=>{if(a&&a.id){const {id,...d}=a;docs.push({col:'activities',id,data:d});}});
  try{const n=await importDocs(docs);lsSet(LKEY,null);note.textContent=`${n} Einträge aus diesem Browser übernommen.`;render();}
  catch(x){note.textContent='Übernehmen hat nicht geklappt. Bitte noch einmal versuchen.';}
});
$('#kWipe').addEventListener('click',async e=>{
  const b=e.currentTarget;
  if(!b.classList.contains('armed')){b.classList.add('armed');b.innerHTML=ic('trash')+'Wirklich alles löschen? Nochmal tippen';setTimeout(()=>{if(b.isConnected){b.classList.remove('armed');b.innerHTML=ic('trash')+'Alle Fit-Daten löschen';}},4000);return;}
  b.classList.remove('armed');b.innerHTML=ic('trash')+'Alle Fit-Daten löschen';
  try{
    if(state.mode==='db'){const {error}=await sb.from('fit_docs').delete().eq('user_id',me.id).neq('col','meta');if(error)throw error;await loadAll();}
    else{lsSet(LKEY,null);resetState();render();}
    toast('Alle Fit-Daten gelöscht.');
  }catch(x){toast('Löschen hat nicht geklappt. Bitte noch einmal versuchen.',true);}
});

''' + s[b:]

# ---------- KI-Fehler: nicht eingerichtet -> ausblenden ----------
# (estimateWithClaude und die Tagesauswertung behandeln not_declared schon so)

# ---------- Auge-Symbole ----------
rep("""  coffee:'""", """  eye:'<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
  eyeoff:'<path d="M3 3l18 18M10.6 6.1A9.6 9.6 0 0 1 12 6c6 0 9.5 6 9.5 6a16.5 16.5 0 0 1-3 3.6M6.6 7.4C4 9.1 2.5 12 2.5 12S6 18 12 18c1.6 0 3-.4 4.2-1M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
  coffee:'""")

# ---------- Kopfzeile / Konto-Reiter ----------
rep("""  t.textContent=state.mode==='db'?'Gespeichert in deinem Konto':state.mode==='local'?'Gespeichert in diesem Browser':'Verbinde …';""",
    """  t.textContent=state.mode==='db'?(me&&me.email||'Mein Konto'):state.mode==='local'?'Ohne Konto · nur dieser Browser':'Verbinde …';""")
rep("""  if(tab==='grundumsatz')renderEnergy();""", """  if(tab==='grundumsatz')renderEnergy();
  if(tab==='konto')renderKonto();""")
rep("""const TABS=['gewicht','essen','bewegung','grundumsatz'];""", """const TABS=['gewicht','essen','bewegung','grundumsatz','konto'];""")
rep("""  TABS.forEach(t=>{$('#tab-'+t).hidden=t!==name;$('#t-'+t).setAttribute('aria-selected',String(t===name));$('#t-'+t).tabIndex=t===name?0:-1;});""",
    """  TABS.forEach(t=>{$('#tab-'+t).hidden=t!==name;const b=$('#t-'+t);if(b){b.setAttribute('aria-selected',String(t===name));b.tabIndex=t===name?0:-1;}});""")
rep("""  const i=TABS.indexOf(tab)+(e.key==='ArrowRight'?1:-1);const n=TABS[(i+TABS.length)%TABS.length];go(n);$('#t-'+n).focus();""",
    """  const T4=TABS.slice(0,4);const i=T4.indexOf(tab)+(e.key==='ArrowRight'?1:-1);const n=T4[(i+T4.length)%T4.length];go(n);$('#t-'+n).focus();""")
rep("""window.addEventListener('hashchange',()=>go(location.hash.slice(1),false));""",
    """window.addEventListener('hashchange',()=>{if(!/=/.test(location.hash))go(location.hash.slice(1),false);});""")
rep("""  const gt=ev.target.closest('[data-goto]');if(gt)go(gt.dataset.goto);""",
    """  const gt=ev.target.closest('[data-goto]');if(gt){go(gt.dataset.goto);window.scrollTo({top:0,behavior:'smooth'});}""")

# ---------- Start ----------
rep("""go(location.hash.slice(1)||'gewicht',false);
connect();""", """tab=HASH_AUTH?'gewicht':(TABS.includes(location.hash.slice(1))?location.hash.slice(1):'gewicht');
async function boot(){
  if(!sb){if(lsGet(MKEY)==='lokal')useLocal();else{showAuth('login');showErr('#authErr','Die Anmeldung konnte nicht geladen werden. Bitte Internet prüfen und die Seite neu laden.');}return;}
  sb.auth.onAuthStateChange((ev,session)=>{
    if(ev==='PASSWORD_RECOVERY'){recovery=true;showAuth('newpw');return;}
    if(ev==='SIGNED_IN'&&session&&!recovery)setTimeout(()=>startCloud(session.user),0);
  });
  let session=null;
  try{const {data}=await sb.auth.getSession();session=data&&data.session;}catch(e){}
  if(recovery)return;
  if(session)startCloud(session.user);
  else if(lsGet(MKEY)==='lokal')useLocal();
  else{showAuth('login');if(authHashErr)showErr('#authErr',/expired|invalid/i.test(authHashErr)?'Der Link ist abgelaufen oder wurde schon benutzt. Bitte melde dich an oder fordere einen neuen Link an.':authHashErr);}
}
if('serviceWorker' in navigator){try{navigator.serviceWorker.register('sw.js');}catch(e){}}
boot();""")

exec(open(pathlib.Path(__file__).with_name('web_premium.py'),encoding='utf-8').read())
exec(open(pathlib.Path(__file__).with_name('web_feedback.py'),encoding='utf-8').read())
exec(open(pathlib.Path(__file__).with_name('web_eingabe.py'),encoding='utf-8').read())
exec(open(pathlib.Path(__file__).with_name('web_test.py'),encoding='utf-8').read())

# Datenbank der Claude-Version und Claude-Aufrufe (claude.use) gibt es hier nicht
assert 'claude.use' not in s, 'claude.use übrig'
OUT.write_text(s, encoding='utf-8')
print('ok', len(s))
