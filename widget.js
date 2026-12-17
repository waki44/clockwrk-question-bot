// Drop into any page: <script src="http://localhost:8000/widget.js"></script>
// Newspaper style: cream paper, serif headline, lime highlighter, rounded, mobile friendly.
(function(){
 const style=document.createElement('style');
 style.textContent=`#cw-btn{position:fixed;right:18px;bottom:18px;background:#111;color:#f7f2e7;border:2px solid #111;border-radius:999px;padding:12px 18px;font:700 15px Georgia,serif;cursor:pointer;z-index:9999;box-shadow:4px 4px 0 #c6f542}
 #cw-panel{position:fixed;right:18px;bottom:76px;width:min(370px,92vw);height:min(560px,78vh);background:#f7f2e7;border:2px solid #111;border-radius:18px;display:none;flex-direction:column;overflow:hidden;z-index:9999;font-family:Georgia,serif;color:#111;box-shadow:8px 8px 0 rgba(17,17,17,.9)}
 #cw-head{padding:14px 16px 10px;border-bottom:3px double #111;text-align:center;background:#f7f2e7}
 #cw-head b{font-size:24px;letter-spacing:-.02em}#cw-head small{display:block;font:11px system-ui;letter-spacing:.18em;text-transform:uppercase;margin-top:3px;color:#444}
 #cw-msgs{flex:1;overflow:auto;padding:14px;display:flex;flex-direction:column;gap:12px;background:repeating-linear-gradient(0deg,transparent,transparent 27px,rgba(17,17,17,.045) 28px),#f7f2e7}
 .cw-m{max-width:88%;padding:10px 12px;border-radius:4px;line-height:1.5;font-size:15px;white-space:pre-wrap;word-break:break-word}
 .cw-u{align-self:flex-end;background:#111;color:#f7f2e7;border-radius:14px 14px 3px 14px}
 .cw-b{align-self:flex-start;color:#111;background:transparent;border-left:4px solid #c6f542;border-radius:0;padding-left:12px}
 .cw-src{font:12px system-ui;margin-top:8px;padding-top:7px;border-top:1px dashed #999}
 .cw-src a{color:#3d6b00;background:rgba(198,245,66,.45);padding:1px 3px;text-decoration:none}.cw-src a:hover{text-decoration:underline}
 #cw-chips{display:flex;gap:7px;flex-wrap:wrap;padding:0 12px 10px;background:#f7f2e7}
 .cw-chip{background:#fff;color:#111;border:1px solid #111;border-radius:999px;padding:7px 11px;font:13px Georgia,serif;cursor:pointer;box-shadow:2px 2px 0 #c6f542}
 .cw-chip:hover{background:#c6f542}
 #cw-form{display:flex;gap:8px;padding:10px;border-top:3px double #111;background:#f7f2e7}
 #cw-in{color:#111;background:#fff;flex:1;border:1px solid #111;border-radius:999px;padding:10px 14px;font:14px Georgia,serif;outline:none}
 #cw-in:focus{box-shadow:0 0 0 3px rgba(198,245,66,.7)}
 #cw-send{background:#111;color:#c6f542;border:0;border-radius:999px;padding:10px 16px;font-weight:800;cursor:pointer}
 .cw-dots{display:inline-flex;gap:4px;align-items:center}
 .cw-dots i{width:7px;height:7px;border-radius:50%;background:#111;animation:cwblink 1s infinite}
 .cw-dots i:nth-child(2){animation-delay:.15s}.cw-dots i:nth-child(3){animation-delay:.3s}
 @keyframes cwblink{0%,80%,100%{opacity:.25;transform:translateY(0)}40%{opacity:1;transform:translateY(-3px)}}`;
 document.head.appendChild(style);
 const btn=document.createElement('button');btn.id='cw-btn';btn.textContent='Ask clockwrk';
 const panel=document.createElement('div');panel.id='cw-panel';
 panel.innerHTML=`<div id="cw-head"><b>Ask clockwrk</b><small>The Daily · Website Question Bot</small></div>
 <div id="cw-msgs"></div>
 <div id="cw-chips">
   <button class="cw-chip" data-q="How much do the plans cost per week?">Pricing</button>
   <button class="cw-chip" data-q="What services do you offer?">Services</button>
   <button class="cw-chip" data-q="How do I book a call?">Book a call</button>
 </div>
 <form id="cw-form"><input id="cw-in" placeholder="Ask anything..." autocomplete="off"><button id="cw-send">Send</button></form>`;
 document.body.append(btn,panel);
 const msgs=panel.querySelector('#cw-msgs'),input=panel.querySelector('#cw-in');
 function add(cls,text){const d=document.createElement('div');d.className='cw-m '+cls;d.textContent=text;msgs.appendChild(d);msgs.scrollTop=msgs.scrollHeight;return d;}
 add('cw-b','Hi! Ask me about what clockwrk does, how it works, plans and pricing. I answer only from clockwrk.io pages.');
 btn.onclick=()=>{panel.style.display=panel.style.display==='flex'?'none':'flex';input.focus();};
 async function ask(q){
   add('cw-u',q);
   const bot=add('cw-b','');
   bot.innerHTML='<span class="cw-dots"><i></i><i></i><i></i></span>';
   try{
     const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q})});
     const reader=r.body.getReader(),dec=new TextDecoder();let buf='',text='',sources=[];
     while(true){const{done,value}=await reader.read();if(done)break;buf+=dec.decode(value);
       for(const part of buf.split('\n\n')){if(!part.startsWith('data:'))continue;
         try{const j=JSON.parse(part.slice(5));if(j.token){text+=j.token;bot.textContent=text;}if(j.sources)sources=j.sources;}catch(_){}}
       buf=buf.slice(buf.lastIndexOf('\n\n')+2);msgs.scrollTop=msgs.scrollHeight;}
     if(sources.length){const s=document.createElement('div');s.className='cw-src';
       s.innerHTML='Source: '+sources.map(u=>`<a href="${u}" target="_blank">${u.replace('https://','')}</a>`).join(' · ');bot.appendChild(s);}
   }catch(_){bot.textContent='Sorry, the bot is not reachable right now.';}
 }
 panel.querySelector('#cw-form').onsubmit=e=>{e.preventDefault();const q=input.value.trim();if(!q)return;input.value='';ask(q);};
 panel.querySelectorAll('.cw-chip').forEach(ch=>ch.onclick=()=>ask(ch.dataset.q));
})();
