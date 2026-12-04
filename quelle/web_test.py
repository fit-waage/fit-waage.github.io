# Wird von make_web.py als Letztes ausgeführt: 7 Tage Premium zum Testen für neue Nutzer
# und robustere Claude-Schätzung beim Essen (Verbindung wird bei Bedarf neu aufgebaut).

# ---------- Premium-Test ----------
rep(r"""let premiumBis=null,premBusy=false;""", r"""let premiumBis=null,premBusy=false,premiumQuelle=null;""")
rep(r"""  try{const {data}=await sb.from('fit_premium').select('bis').maybeSingle();premiumBis=data&&data.bis||null;}catch(e){}""",
r"""  /* Neue Nutzer bekommen beim ersten Anmelden einmalig 7 Tage Premium zum Testen (entscheidet die Datenbank) */
  let neu=false;try{const r=await sb.rpc('fit_test_start');neu=!!(r&&r.data===true);}catch(e){}
  try{const {data}=await sb.from('fit_premium').select('bis,quelle').maybeSingle();premiumBis=data&&data.bis||null;premiumQuelle=data&&data.quelle||null;}catch(e){}
  if(neu&&isPremium())setTimeout(()=>toast('Willkommen! Du kannst alle Premium-Funktionen 7 Tage lang kostenlos testen.'),1200);""")
rep(r"""          <p class="note">Premium wird bald als Monatsabo angeboten. Bis dahin schaltet der Admin es frei.</p>""",
r"""          <p class="note" id="premNote">Neue Nutzer können Premium 7 Tage kostenlos testen. Danach gibt es Premium bald als Monatsabo.</p>""")
rep(r"""function needPremium(){if(isPremium())return false;$('#premInfo').hidden=false;""",
r"""const testVorbei=()=>premiumQuelle==='test'&&!!premiumBis&&new Date(premiumBis)<=new Date();
function needPremium(){if(isPremium())return false;
  $('#premNote').textContent=testVorbei()?'Deine 7 Tage Premium zum Testen sind vorbei. Premium gibt es bald als Monatsabo, dann kannst du es wieder freischalten.':'Neue Nutzer können Premium 7 Tage kostenlos testen. Danach gibt es Premium bald als Monatsabo.';
  $('#premInfo').hidden=false;""")
rep(r"""  $('#kPrem').innerHTML=cloud?(isPremium()?ic('crown')+' Premium aktiv'+(new Date(premiumBis).getFullYear()<2090?' bis '+new Date(premiumBis).toLocaleDateString('de-DE'):''):ic('lock')+' Basis-Version. Foto vom Essen und Barcode-Scan gibt es mit Premium.'):'';""",
r"""  $('#kPrem').innerHTML=cloud?(isPremium()?ic('crown')+(premiumQuelle==='test'?' Premium-Test aktiv bis '+new Date(premiumBis).toLocaleDateString('de-DE')+' (noch '+Math.max(1,Math.ceil((new Date(premiumBis)-new Date())/864e5))+' Tage). Danach gibt es Premium bald als Monatsabo.':' Premium aktiv'+(new Date(premiumBis).getFullYear()<2090?' bis '+new Date(premiumBis).toLocaleDateString('de-DE'):''))
    :ic('lock')+(testVorbei()?' Dein Premium-Test ist vorbei. Premium gibt es bald als Monatsabo, dann kannst du es wieder freischalten.':' Basis-Version. Foto vom Essen, Spracheingabe beim Essen und Barcode-Scan gibt es mit Premium.')):'';""")
rep(r"""me=null;isAdmin=false;adminLoaded=false;sampleFn=null;premiumBis=null;""", r"""me=null;isAdmin=false;adminLoaded=false;sampleFn=null;premiumBis=null;premiumQuelle=null;""")

# ---------- Claude-Schätzung robuster ----------
# Beim Start: fehlgeschlagene Verbindung nach kurzer Pause noch einmal versuchen
rep(r"""  try{const r=await aiCall({ping:true});sampleFn=r&&r.ok?AI:null;}catch(e){sampleFn=null;}
  render();""", r"""  for(let i=0;i<2&&!sampleFn;i++){
    try{const r=await aiCall({ping:true});sampleFn=r&&r.ok?AI:null;}catch(e){sampleFn=null;}
    if(!sampleFn&&i===0)await new Promise(r=>setTimeout(r,3000));
  }
  render();""")
# Beim Eintragen: ohne Verbindung erst neu verbinden, Schätzung bei Fehler einmal wiederholen
rep(r"""  try{
    let items;
    if(mk!==null){""", r"""  try{
    let items;
    if(mk===null&&!sampleFn&&state.mode==='db'){try{const r=await aiCall({ping:true});if(r&&r.ok){sampleFn=AI;$('#foodBtnTxt').textContent='Claude schätzt …';}}catch(e){}}
    if(mk!==null){""")
rep(r"""      try{items=await estimateWithClaude(text);}""",
r"""      try{try{items=await estimateWithClaude(text);}catch(e1){if(e1&&(e1.code==='rate_limited'||e1.code==='session_expired'))throw e1;await new Promise(r=>setTimeout(r,800));items=await estimateWithClaude(text);}}""")
