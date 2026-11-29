# Wird von make_web.py nach web_feedback.py ausgeführt: Spracheingabe beim Essen.
rep(r"""            <textarea class="txt" id="foodText" rows="2" placeholder="z. B. halbes Honigbrötchen, Kaffee mit Milch, 1 Paprika"></textarea></div>""",
r"""            <div class="micbox"><textarea class="txt" id="foodText" rows="2" placeholder="z. B. halbes Honigbrötchen, Kaffee mit Milch, 1 Paprika"></textarea><button type="button" class="micbtn" id="micBtn" aria-pressed="false" aria-label="Spracheingabe (Premium)" hidden><span data-ic="mic"></span><span class="pbadge micprem"><span data-ic="crown"></span></span></button></div>
            <p class="note" id="micMsg" hidden></p></div>""")
rep(r""".prem-row{""", r""".micbox{position:relative}
.micbox textarea.txt{padding-right:56px}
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
  if(!SR)return;
  btn.hidden=false;
  let rec=null,base='',on=false;
  const say=(t,bad)=>{msg.textContent=t||'';msg.hidden=!t;msg.className=bad?'err':'note';};
  const stop=()=>{on=false;btn.setAttribute('aria-pressed','false');btn.setAttribute('aria-label','Spracheingabe');};
  btn.addEventListener('click',()=>{
    if(on&&rec){rec.stop();return;}
    if(needPremium())return;
    try{rec=new SR();}catch(e){say('Die Spracheingabe ist in diesem Browser nicht verfügbar.',true);return;}
    rec.lang='de-DE';rec.interimResults=true;rec.continuous=false;rec.maxAlternatives=1;
    base=ta.value.trim();
    rec.onresult=ev=>{let t='';for(let i=0;i<ev.results.length;i++)t+=ev.results[i][0].transcript;
      ta.value=(base?base+', ':'')+t.trim();};
    rec.onerror=ev=>{const c=ev.error;
      say(c==='not-allowed'||c==='service-not-allowed'?'Bitte erlaube der Seite den Zugriff aufs Mikrofon (Einstellungen des Browsers).':c==='no-speech'?'Ich habe nichts gehört. Tippe aufs Mikrofon und sprich gleich los.':c==='network'?'Für die Spracheingabe braucht der Browser Internet.':'Die Spracheingabe hat nicht geklappt. Bitte noch einmal versuchen.',true);};
    rec.onend=()=>{stop();if(!msg.classList.contains('err'))say(ta.value.trim()?'Passt alles? Dann auf „Auswerten und eintragen“ tippen.':'');};
    try{rec.start();on=true;btn.setAttribute('aria-pressed','true');btn.setAttribute('aria-label','Spracheingabe beenden');say('Ich höre zu … sag einfach, was du gegessen hast.');}
    catch(e){stop();say('Die Spracheingabe konnte nicht starten.',true);}
  });
})();

/* ---------- Konto-Seite ---------- */""")
