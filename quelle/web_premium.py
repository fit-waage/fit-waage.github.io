# Wird von make_web.py am Ende ausgeführt: Premium-Funktionen (Foto vom Essen, Barcode) und Premium-Verwaltung.
# Arbeitet auf der fertigen Web-HTML in s, mit rep() aus make_web.py.

rep(r"""  coffee:'""", r"""  camera:'<path d="M4 8h3l2-2.5h6L17 8h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
  barcode:'<path d="M4 6v12M7 6v12M10.5 6v12M13 6v12M16.5 6v12M20 6v12"/>',
  lock:'<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
  image:'<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.8"/><path d="M20.5 16l-5-5-8 8.5"/>',
  mic:'<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/>',
  crown:'<path d="M4 18h16l1-10-5 4-4-6-4 6-5-4z"/>',
  coffee:'""")

rep(r"""        <h2><span data-ic="plus"></span>Essen eintragen</h2>
        <form id="foodForm" novalidate>""", r"""        <h2><span data-ic="plus"></span>Essen eintragen</h2>
        <div class="prem-row">
          <button type="button" class="btn ghost prem" id="photoBtn"><span data-ic="camera"></span>Foto vom Essen<span class="pbadge"><span data-ic="crown"></span>Premium</span></button>
          <button type="button" class="btn ghost prem" id="scanBtn" aria-pressed="false"><span data-ic="barcode"></span><span id="scanBtnTxt">Barcode scannen</span><span class="pbadge"><span data-ic="crown"></span>Premium</span></button>
        </div>
        <div class="photo-pick" id="photoPick" hidden><button type="button" class="btn ghost" id="photoCam"><span data-ic="camera"></span>Foto aufnehmen</button><button type="button" class="btn ghost" id="photoGalBtn"><span data-ic="image"></span>Aus der Galerie</button></div>
        <input type="file" id="photoIn" accept="image/*" capture="environment" hidden>
        <input type="file" id="photoGal" accept="image/*" hidden>
        <p class="note" id="premStatus" hidden></p>
        <div class="scan" id="scanBox" hidden>
          <video id="scanVideo" playsinline muted hidden></video>
          <p class="note" id="scanMsg"></p>
          <div class="fields"><div class="field"><label for="eanIn">Nummer unter dem Barcode</label><input class="txt" id="eanIn" inputmode="numeric" autocomplete="off" placeholder="z. B. 4001686301265"></div>
            <div class="field" style="justify-content:flex-end"><button type="button" class="btn ghost" id="eanGo">Suchen</button></div></div>
          <button type="button" class="btn ghost" id="scanClose">Schließen</button>
        </div>
        <div class="offcard" id="offCard" hidden></div>
        <div class="preminfo" id="premInfo" hidden>
          <b><span data-ic="crown"></span> Premium</b>
          <p>Mit Premium fotografierst du dein Essen oder wählst ein Foto aus der Galerie, und Claude schätzt die Nährwerte. Du kannst einfach sagen, was du gegessen hast, statt es zu tippen. Oder du scannst den Barcode einer Verpackung und bekommst die echten Werte vom Hersteller.</p>
          <p class="note">Premium wird bald als Monatsabo angeboten. Bis dahin schaltet der Admin es frei.</p>
          <button type="button" class="btn ghost" id="premClose">Alles klar</button>
        </div>
        <form id="foodForm" novalidate>""")

rep(r""".fopt{display:grid;""", r""".prem-row{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.prem-row .btn[aria-pressed="true"]{background:var(--go);color:var(--on-go)}
.prem-row .btn{align-self:stretch;min-height:52px;font-size:.95rem;padding:0 10px;flex-wrap:wrap}
.pbadge{display:inline-flex;align-items:center;gap:3px;padding:2px 7px;border-radius:999px;background:var(--sun);color:#3A2500;font:800 .62rem var(--font-body);letter-spacing:.04em}
.pbadge .ic{width:12px;height:12px;fill:#3A2500;stroke:none}
.scan,.offcard,.preminfo{display:flex;flex-direction:column;gap:10px;padding:14px;border-radius:16px;border:1.5px solid var(--go);background:var(--go-soft)}
.preminfo{border-color:var(--sun);background:var(--sun-soft)}
.preminfo p{margin:0}
.preminfo b{font-family:var(--font-display);font-size:1.3rem;display:flex;align-items:center;gap:6px}
.preminfo b .ic{fill:var(--sun);stroke:var(--sun-ink)}
#scanVideo{width:100%;max-height:260px;border-radius:12px;background:#000;object-fit:cover}
.offcard h3{font-size:1.25rem}
.offcard .per{font-size:.86rem;color:var(--muted)}
.offcard .big2{font-family:var(--font-display);font-size:1.8rem;font-weight:800;color:var(--go)}
.fopt{display:grid;""")

rep(r"""/* ---------- Konto-Seite ---------- */""", r"""/* ---------- Premium: Foto vom Essen & Barcode ---------- */
let premiumBis=null,premBusy=false;
const isPremium=()=>state.mode==='db'&&!!premiumBis&&new Date(premiumBis)>new Date();
async function loadPremium(){
  if(state.mode!=='db')return;
  try{const {data}=await sb.from('fit_premium').select('bis').maybeSingle();premiumBis=data&&data.bis||null;}catch(e){}
  renderPremium();render();
}
function renderPremium(){const p=isPremium();document.querySelectorAll('.pbadge').forEach(b=>b.hidden=p);}
function premStatus(t,bad){const el=$('#premStatus');el.textContent=t||'';el.hidden=!t;el.className=bad?'err':'note';}
function needPremium(){if(isPremium())return false;$('#premInfo').hidden=false;$('#premInfo').scrollIntoView({behavior:'smooth',block:'nearest'});return true;}
$('#premClose').addEventListener('click',()=>{$('#premInfo').hidden=true;});
$('#photoBtn').addEventListener('click',()=>{
  if(needPremium())return;
  if(!sampleFn){premStatus('Die Claude-Auswertung ist gerade nicht erreichbar. Bitte später noch einmal versuchen.',true);return;}
  $('#photoPick').hidden=!$('#photoPick').hidden;
});
$('#photoCam').addEventListener('click',()=>{$('#photoPick').hidden=true;$('#photoIn').click();});
$('#photoGalBtn').addEventListener('click',()=>{$('#photoPick').hidden=true;$('#photoGal').click();});
async function shrinkImage(file){
  const img=await createImageBitmap(file);
  const k=Math.min(1,1280/Math.max(img.width,img.height));
  const c=document.createElement('canvas');c.width=Math.round(img.width*k);c.height=Math.round(img.height*k);
  c.getContext('2d').drawImage(img,0,0,c.width,c.height);
  return c.toDataURL('image/jpeg',0.82).split(',')[1];
}
async function onPhoto(e){
  const f=e.target.files&&e.target.files[0];e.target.value='';if(!f||premBusy)return;
  premBusy=true;$('#photoBtn').disabled=true;premStatus('Claude schaut sich dein Foto an …');
  try{
    const data=await shrinkImage(f);
    const hint=$('#foodText').value.trim();
    const prompt='Auf dem Foto ist Essen oder ein Getränk, das jemand gleich isst oder gegessen hat. Erkenne jedes Lebensmittel und schätze Menge und Nährwerte realistisch (deutsche Portionen).'
      +(hint?' Hinweis der Person: «'+hint.slice(0,300)+'»':'')
      +'\nAntworte NUR mit einem JSON-Array, ein Objekt pro Lebensmittel, höchstens 10 Einträge. Felder: "name" (kurzer deutscher Name mit geschätzter Menge, korrekte Rechtschreibung: beginnt groß, Substantive groß, z. B. \"1 Teller Spaghetti Bolognese\"), "kcal", "protein", "carbs", "fat", "fiber", "sugar" (Zahlen, Gramm), "groups" (Liste aus: gemuese, obst, vollkorn, weissmehl, eiweiss, milch, fisch, nuesse, huelsen, suess, getraenk_zucker, fastfood, alkohol).\nIst auf dem Foto kein Essen zu sehen, antworte mit [].';
    const r=await aiCall({prompt,tier:'default',image:{media_type:'image/jpeg',data}});
    const arr=looseJSON(String(r&&r.text||''));
    if(!Array.isArray(arr)||!arr.length){premStatus('Auf dem Foto habe ich kein Essen erkannt. Versuch es mit mehr Licht oder näher dran.',true);return;}
    const items=arr.slice(0,10).filter(o=>o&&typeof o==='object').map(o=>mkItem({...o,src:'foto'}));
    await addItems(items);
    const k=items.reduce((a,i)=>a+i.kcal,0);
    premStatus('Erkannt und eingetragen: '+items.map(i=>i.name).join(', ')+'. Zusammen '+fmt0(k)+' kcal. Du kannst jeden Wert unten anpassen.');
    $('#foodText').value='';
  }catch(x){
    const c=x&&x.code;
    premStatus(c==='premium_required'?'Für Fotos brauchst du Premium.':c==='rate_limited'?'Heute sind die Claude-Auswertungen aufgebraucht oder Claude ist ausgelastet. Bitte später noch einmal.':c==='invalid_json'?'Claude konnte das Foto nicht sicher auswerten. Versuch es noch einmal.':'Das Foto konnte nicht ausgewertet werden. Bitte noch einmal versuchen.',true);
  }finally{premBusy=false;$('#photoBtn').disabled=false;}
}
$('#photoIn').addEventListener('change',onPhoto);
$('#photoGal').addEventListener('change',onPhoto);

/* Barcode: Kamera mit BarcodeDetector, sonst Nummer eintippen; Nährwerte von Open Food Facts */
let scanStream=null,scanTimer=null,offProduct=null;
function closeCam(){clearTimeout(scanTimer);if(scanStream){scanStream.getTracks().forEach(t=>t.stop());scanStream=null;}$('#scanVideo').hidden=true;}
function setScanOpen(open){$('#scanBox').hidden=!open;$('#scanBtn').setAttribute('aria-pressed',String(open));$('#scanBtnTxt').textContent=open?'Scanner schließen':'Barcode scannen';if(!open)closeCam();}
$('#scanBtn').addEventListener('click',async()=>{
  if(!$('#scanBox').hidden){setScanOpen(false);return;}
  if(needPremium())return;
  setScanOpen(true);$('#offCard').hidden=true;$('#eanIn').value='';premStatus('');
  $('#scanBox').scrollIntoView({behavior:'smooth',block:'nearest'});
  if(!('BarcodeDetector' in window)||!navigator.mediaDevices){$('#scanMsg').textContent='Dein Browser kann Barcodes nicht selbst lesen. Tipp einfach die Nummer unter dem Barcode ein.';return;}
  try{
    const det=new BarcodeDetector({formats:['ean_13','ean_8','upc_a','upc_e']});
    const stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'},audio:false});
    if($('#scanBox').hidden){stream.getTracks().forEach(t=>t.stop());return;}
    scanStream=stream;
    const v=$('#scanVideo');v.srcObject=scanStream;v.hidden=false;await v.play();
    $('#scanMsg').textContent='Halte den Barcode ruhig in die Kamera.';
    const tick=async()=>{
      if(!scanStream)return;
      try{const r=await det.detect(v);if(r&&r[0]&&r[0].rawValue){const code=r[0].rawValue;closeCam();$('#eanIn').value=code;lookupEAN(code);return;}}catch(e){}
      scanTimer=setTimeout(tick,250);
    };
    tick();
  }catch(e){closeCam();$('#scanMsg').textContent='Die Kamera ist nicht freigegeben. Tipp die Nummer unter dem Barcode ein oder erlaube den Kamerazugriff.';}
});
$('#scanClose').addEventListener('click',()=>setScanOpen(false));
$('#eanGo').addEventListener('click',()=>lookupEAN($('#eanIn').value));
$('#eanIn').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();lookupEAN($('#eanIn').value);}});
function offGroups(p,per){
  const t=(p.categories_tags||[]).join(' '),g=new Set();
  if(/dairies|cheeses|yogurts|milks/.test(t))g.add('milch');
  if(/vegetables/.test(t))g.add('gemuese');
  if(/fruits/.test(t)&&!/juices|fruit-based-beverages/.test(t))g.add('obst');
  if(/whole-grain|wholemeal|wholewheat/.test(t))g.add('vollkorn');
  if(/nuts/.test(t))g.add('nuesse');
  if(/fishes|seafood/.test(t))g.add('fisch');
  if(/legumes|pulses/.test(t))g.add('huelsen');
  if(/sweet-snacks|chocolates|confectioneries|biscuits|candies|desserts/.test(t))g.add('suess');
  if(/beverages/.test(t)&&per.sugar>2.5)g.add('getraenk_zucker');
  if(/alcoholic/.test(t))g.add('alkohol');
  if(per.kcal>0&&per.protein*4/per.kcal>=0.25)g.add('eiweiss');
  return[...g];
}
async function lookupEAN(raw){
  const code=String(raw||'').replace(/\D/g,'');
  if(code.length<8||code.length>14){$('#scanMsg').textContent='Die Nummer hat 8 bis 13 Ziffern. Bitte noch einmal prüfen.';return;}
  $('#scanMsg').textContent='Suche das Produkt …';
  try{
    const r=await fetch('https://world.openfoodfacts.org/api/v2/product/'+code+'.json?fields=product_name,product_name_de,brands,nutriments,serving_quantity,quantity,categories_tags');
    const j=await r.json();
    if(!j||j.status!==1||!j.product){$('#scanMsg').textContent='Dieses Produkt kenne ich noch nicht. Trag es mit Text oder Foto ein.';return;}
    const p=j.product,n=p.nutriments||{};
    const num0=v=>{const x=Number(v);return isFinite(x)?x:0;};
    const per={kcal:num0(n['energy-kcal_100g'])||num0(n['energy_100g'])/4.184,protein:num0(n.proteins_100g),carbs:num0(n.carbohydrates_100g),fat:num0(n.fat_100g),fiber:num0(n.fiber_100g),sugar:num0(n.sugars_100g)};
    const unit=/ml|cl|\bl\b/i.test(p.quantity||'')?'ml':'g';
    const name=[String(p.product_name_de||p.product_name||'').trim(),String(p.brands||'').split(',')[0].trim()].filter(Boolean).join(' · ')||('Produkt '+code);
    offProduct={name,per,unit,serving:num0(p.serving_quantity),groups:offGroups(p,per)};
    setScanOpen(false);renderOff(offProduct.serving||100);
  }catch(e){$('#scanMsg').textContent='Die Produktdatenbank ist gerade nicht erreichbar. Bitte später noch einmal versuchen.';}
}
function renderOff(amount){
  const P=offProduct,el=$('#offCard');if(!P)return;
  const k=P.per.kcal*amount/100;
  el.innerHTML='<h3>'+esc(P.name)+'</h3>'
    +'<span class="per">pro 100 '+P.unit+': '+fmt0(P.per.kcal)+' kcal · '+fmtG(P.per.protein)+' g Eiweiß · '+fmtG(P.per.carbs)+' g KH · '+fmtG(P.per.fat)+' g Fett · '+fmtG(P.per.sugar)+' g Zucker</span>'
    +'<div class="fields"><div class="field"><label for="offAmt">Menge</label><div class="inp"><input id="offAmt" inputmode="decimal" value="'+fmtG(amount)+'"><span class="u">'+P.unit+'</span></div></div>'
    +'<div class="field"><span class="flabel">Das sind</span><span class="big2" id="offK">'+fmt0(k)+' kcal</span></div></div>'
    +'<div class="seg">'+(P.serving?'<button type="button" data-offq="'+P.serving+'">1 Portion ('+fmtG(P.serving)+' '+P.unit+')</button>':'')+'<button type="button" data-offq="100">100 '+P.unit+'</button>'
    +'<button type="button" data-offq="'+(P.serving?P.serving*2:200)+'">'+(P.serving?'2 Portionen':'200 '+P.unit)+'</button></div>'
    +'<div class="seg"><button type="button" class="btn" id="offAdd">'+ic('plus')+'Eintragen</button><button type="button" class="btn ghost" id="offCancel">Abbrechen</button></div>';
  el.hidden=false;el.scrollIntoView({behavior:'smooth',block:'nearest'});
}
$('#offCard').addEventListener('input',e=>{if(e.target.id==='offAmt'){const a=num(e.target.value);$('#offK').textContent=isNum(a)&&a>0?fmt0(offProduct.per.kcal*a/100)+' kcal':'–';}});
$('#offCard').addEventListener('click',async e=>{
  const q=e.target.closest('[data-offq]');if(q){renderOff(+q.dataset.offq);return;}
  if(e.target.closest('#offCancel')){$('#offCard').hidden=true;offProduct=null;return;}
  if(e.target.closest('#offAdd')){
    const a=num($('#offAmt').value);if(!isNum(a)||a<=0||a>5000){$('#offAmt').focus();return;}
    const P=offProduct,f=a/100;
    const it=mkItem({name:P.name+' ('+fmtG(a)+' '+P.unit+')',kcal:P.per.kcal*f,protein:P.per.protein*f,carbs:P.per.carbs*f,fat:P.per.fat*f,fiber:P.per.fiber*f,sugar:P.per.sugar*f,groups:P.groups,src:'barcode'});
    try{await addItems([it]);toast(it.name+' eingetragen: '+fmt0(it.kcal)+' kcal.');$('#offCard').hidden=true;offProduct=null;}
    catch(x){toast('Eintragen hat nicht geklappt.',true);}
  }
});

/* ---------- Konto-Seite ---------- */""")

# Premium nach dem Laden holen, beim Abmelden zurücksetzen
rep(r"""  setupAI();
  sb.rpc('is_app_admin')""", r"""  setupAI();loadPremium();
  sb.rpc('is_app_admin')""")
rep(r"""me=null;isAdmin=false;adminLoaded=false;sampleFn=null;""", r"""me=null;isAdmin=false;adminLoaded=false;sampleFn=null;premiumBis=null;renderPremium();""")
# KI-Fehler 402 erkennen
rep(r"""  if(res.status===429)throw{code:'rate_limited'};""", r"""  if(res.status===429)throw{code:'rate_limited'};
  if(res.status===402)throw{code:'premium_required'};""")
# Konto: Premium-Status zeigen
rep(r"""      <p class="lead" id="kWho"></p>""", r"""      <p class="lead" id="kWho"></p>
      <p class="note" id="kPrem"></p>""")
rep(r"""  $('#kCloud').hidden=!cloud;$('#kLocal').hidden=cloud;""", r"""  $('#kCloud').hidden=!cloud;$('#kLocal').hidden=cloud;
  $('#kPrem').innerHTML=cloud?(isPremium()?ic('crown')+' Premium aktiv'+(new Date(premiumBis).getFullYear()<2090?' bis '+new Date(premiumBis).toLocaleDateString('de-DE'):''):ic('lock')+' Basis-Version. Foto vom Essen und Barcode-Scan gibt es mit Premium.'):'';""")

# Admin: Premium verwalten
rep(r"""    const [u,f]=await Promise.all([sb.rpc('admin_users'),sb.rpc('fit_admin_nutzer')]);
    if(u.error)throw u.error;
    admUsers=u.data||[];admFit={};""", r"""    const [u,f,pr]=await Promise.all([sb.rpc('admin_users'),sb.rpc('fit_admin_nutzer'),sb.rpc('fit_admin_premium_liste')]);
    if(u.error)throw u.error;
    admUsers=u.data||[];admFit={};admPrem={};
    ((pr&&pr.data)||[]).forEach(x=>{admPrem[x.user_id]=x.bis;});""")
rep(r"""let admUsers=[],admFit={},""", r"""let admPrem={},admUsers=[],admFit={},""")
rep(r"""    const badges=(u.ich?'<span class="badge-s green">du</span>':'')""", r"""    const pb=admPrem[u.id],pAct=pb&&new Date(pb)>new Date();
    const badges=(pAct?'<span class="badge-s sun">Premium'+(new Date(pb).getFullYear()<2090?' bis '+d(pb):'')+'</span>':'')+(u.ich?'<span class="badge-s green">du</span>':'')""")
rep(r"""      +`<button type="button" class="btn ghost danger" data-adm="del" data-uid="${id}">${ic('trash')}Löschen</button></div>`;""", r"""      +(pAct?`<button type="button" class="btn ghost" data-adm="prem-off" data-uid="${id}" ${admBusy?'disabled':''}>${ic('lock')}Premium beenden</button>`:`<button type="button" class="btn ghost" data-adm="prem-1m" data-uid="${id}" ${admBusy?'disabled':''}>${ic('crown')}Premium 1 Monat</button><button type="button" class="btn ghost" data-adm="prem-1y" data-uid="${id}" ${admBusy?'disabled':''}>${ic('crown')}Premium 1 Jahr</button>`)
      +`<button type="button" class="btn ghost danger" data-adm="del" data-uid="${id}">${ic('trash')}Löschen</button></div>`;""")
rep(r"""  if(k==='del-ok')run(()=>rpc('admin_delete_user',{uid:u.id}),u.email+' wurde gelöscht.');""", r"""  if(k==='del-ok')run(()=>rpc('admin_delete_user',{uid:u.id}),u.email+' wurde gelöscht.');
  if(k==='prem-1m'||k==='prem-1y'){const b=new Date();if(k==='prem-1m')b.setMonth(b.getMonth()+1);else b.setFullYear(b.getFullYear()+1);run(()=>rpc('fit_admin_set_premium',{uid:u.id,p_bis:b.toISOString()}),u.email+' hat Premium bis '+b.toLocaleDateString('de-DE')+'.');}
  if(k==='prem-off')run(()=>rpc('fit_admin_set_premium',{uid:u.id,p_bis:null}),'Premium für '+u.email+' beendet.');""")
