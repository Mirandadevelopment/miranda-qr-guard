"""Local web UI. Binds 127.0.0.1 only, never fetches analyzed links."""
from __future__ import annotations
import json, os, threading, webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from . import __version__
from .analyzer import analyze
from .footprint import audit_footprint

DATA=Path(os.environ.get("MIRANDA_QR_GUARD_HOME", Path.cwd()/".miranda-qr-guard"))
HIST=DATA/"history.json"; LOCK=threading.Lock()

def load():
    try: return json.loads(HIST.read_text(encoding="utf-8"))
    except Exception: return []
def save(items):
    DATA.mkdir(parents=True,exist_ok=True); HIST.write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding="utf-8")
def record(result):
    item={"at":datetime.now(timezone.utc).isoformat(),"input":result["input"][:500],"kind":result["kind"],"risk":result["risk"],"level":result["level"]}
    with LOCK:
        items=load(); items.append(item); save(items[-200:]); return items[-200:]
def stats(items):
    buckets={"baixo":0,"atenção":0,"médio":0,"alto":0}
    for i in items:
        r=i["risk"]; buckets["alto" if r>=70 else "médio" if r>=40 else "atenção" if r>=15 else "baixo"]+=1
    return {"total":len(items),"buckets":buckets,"avg_risk":round(sum(i["risk"] for i in items)/len(items),1) if items else 0,
            "timeline":[{"at":i["at"],"risk":i["risk"]} for i in items[-30:]]}

HTML=r"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Miranda QR Guard</title><style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,Segoe UI,Arial;background:#070b14;color:#e8eefc}
.wrap{max-width:1080px;margin:auto;padding:22px}header{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
h1{margin:0;font-size:30px}h1 span{color:#35d0ba}.sub{color:#9fb0d0}.badge{border:1px solid #24406b;border-radius:999px;padding:6px 12px;color:#9fd8ff}
.card{background:#0e1626;border:1px solid #1d2c49;border-radius:16px;padding:18px;margin:16px 0;box-shadow:0 10px 30px #0006}
input[type=text]{width:100%;background:#081020;color:#fff;border:1px solid #2a4066;border-radius:12px;padding:12px;font-size:16px}
textarea{width:100%;min-height:96px;background:#081020;color:#fff;border:1px solid #2a4066;border-radius:12px;padding:12px;font-size:16px}
button{background:#35d0ba;color:#04231e;border:0;border-radius:10px;padding:12px 18px;font-weight:700;cursor:pointer}
button.ghost{background:#16233c;color:#cfe2ff;border:1px solid #2a4066}.row{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}.big{font-size:52px;font-weight:800}
.bar{height:14px;background:#16233c;border-radius:99px;overflow:hidden}.bar i{display:block;height:100%;background:linear-gradient(90deg,#35d0ba,#ffd166,#ff5d73);transition:width .5s}
.ev{border-left:4px solid #ffd166;padding:8px 12px;margin:10px 0;background:#0a1322;border-radius:8px}.critica{border-color:#ff5d73}.alta{border-color:#ff9f43}.info{border-color:#35d0ba}
small{color:#9fb0d0}code{color:#9fd8ff;word-break:break-all}li{margin:6px 0}.hist button{display:block;width:100%;text-align:left;margin:6px 0;background:#0a1322;color:#dbe7ff;border:1px solid #1d2c49}
canvas{width:100%;height:180px;background:#081020;border-radius:12px}
</style></head><body><div class="wrap">
<header><div><h1>Miranda <span>QR Guard</span></h1><div class="sub">Cole o link/texto do QR antes de abrir. Análise offline: o link suspeito nunca é aberto.</div></div>
<div class="badge">v__VERSION__ · por Allan Miranda · Mirandadeveloper</div></header>
<section class="card"><label for="q"><b>Conteúdo do QR</b></label>
<textarea id="q" placeholder="Ex.: https://exemplo.com/pagina ou texto lido pelo leitor de QR"></textarea>
<div class="row"><button id="go">Analisar sem abrir</button>
<button class="ghost" data-ex="https://www.gov.br/pt-br">Exemplo oficial</button>
<button class="ghost" data-ex="http://gov.br-pix-verificar-login.exemplo-golpe.com/entrar?token=abc">Exemplo suspeito fictício</button>
<button class="ghost" data-ex="https://bit.ly/exemplo">Exemplo encurtado fictício</button></div>
<small>Exemplos são fictícios/oficiais só para demonstração. Nada é acessado na internet.</small></section>
<section class="card" id="out" hidden></section>
<div class="grid"><section class="card"><h3>Gráfico de risco</h3><canvas id="chart" width="900" height="360"></canvas><p id="stats" class="sub"></p></section>
<section class="card"><h3>Histórico local</h3><div class="hist" id="hist"></div>
<div class="row"><button class="ghost" id="export">Exportar histórico JSON</button><button class="ghost" id="clear">Limpar histórico</button></div></section></div>
<section class="card"><h3>Auditoria da sua pegada digital</h3>
<p class="sub">Gera links publicos do <b>seu</b> username para voce conferir manualmente. Sem scraping, sem acessar plataformas, sem rastrear terceiros.</p>
<label for="user"><b>Seu username</b></label><input type="text" id="user" placeholder="Ex.: mirandadeveloper" autocomplete="off">
<label style="display:block;margin:12px 0"><input type="checkbox" id="consent"> Confirmo que este username e meu ou tenho autorizacao do dono.</label>
<div class="row"><button id="foot">Gerar links e checklist</button></div><div id="footout"></div></section>
<section class="card"><h3>Como usar na rua</h3><ol>
<li>Aponte a câmera e copie o texto do QR sem tocar em abrir.</li><li>Cole aqui e veja score e evidências.</li>
<li>Banco, Pix ou governo: feche e abra o app oficial você mesmo.</li><li>Nunca digite senha ou código vindo de QR colado em poste, mesa ou papel.</li></ol></section>
</div><script>
const $=s=>document.querySelector(s);let last=null;
document.querySelectorAll('[data-ex]').forEach(b=>b.onclick=()=>{$('#q').value=b.dataset.ex;run()});
$('#go').onclick=run;
async function run(){const text=$('#q').value.trim();if(!text)return alert('Cole o conteúdo do QR.');
 const r=await fetch('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})});
 last=await r.json();render(last);refresh();}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function render(d){const o=$('#out');o.hidden=false;o.innerHTML=`
 <div class="grid"><div><div class="sub">Risco</div><div class="big">${d.risk}<small>/100</small></div>
 <div class="bar"><i style="width:${d.risk}%"></i></div><p><b>${esc(d.level)}</b> · tipo ${esc(d.kind)} · link aberto: não</p></div>
 <div><h3>Veredito</h3><p>${esc(d.verdict)}</p><p><code>${esc(d.input)}</code></p>
 <button class="ghost" id="copy">Copiar resumo</button></div></div>
 <h3>Evidências</h3>${d.evidence.map(e=>`<div class="ev ${esc(e.severity)}"><b>${esc(e.title)}</b> <small>${esc(e.severity)} · ${e.points>0?'+':''}${e.points}</small><br>${esc(e.detail)}</div>`).join('')||'<p>Sem evidências.</p>'}
 <h3>Partes decodificadas</h3><code>${esc(JSON.stringify(d.parts))}</code>
 <h3>O que fazer</h3><ul>${d.actions.map(a=>`<li>${esc(a)}</li>`).join('')}</ul>`;
 $('#copy').onclick=()=>navigator.clipboard.writeText(`Miranda QR Guard: risco ${d.risk}/100 (${d.level}). ${d.verdict}`);}
async function refresh(){const d=await (await fetch('/api/history')).json();
 $('#stats').textContent=`${d.stats.total} análises · risco médio ${d.stats.avg_risk} · baixo ${d.stats.buckets['baixo']} · atenção ${d.stats.buckets['atenção']} · médio ${d.stats.buckets['médio']} · alto ${d.stats.buckets['alto']}`;
 $('#hist').innerHTML=d.items.slice().reverse().slice(0,20).map(i=>`<button data-t="${esc(i.input)}">${i.risk}/100 · ${esc(i.level)} · ${esc(i.input.slice(0,70))}</button>`).join('')||'<small>Sem análises ainda.</small>';
 document.querySelectorAll('#hist button').forEach(b=>b.onclick=()=>{$('#q').value=b.dataset.t;run()});
 draw(d.stats.timeline);}
function draw(t){const c=$('#chart'),x=c.getContext('2d');x.clearRect(0,0,c.width,c.height);
 x.strokeStyle='#24406b';[70,40,15].forEach(v=>{const y=c.height-v/100*c.height;x.beginPath();x.moveTo(0,y);x.lineTo(c.width,y);x.stroke();
 x.fillStyle='#9fb0d0';x.fillText(v,8,y-4)});if(!t.length){x.fillStyle='#9fb0d0';x.fillText('Analise um QR para ver o gráfico.',20,40);return}
 const w=c.width/Math.max(t.length,1);t.forEach((p,i)=>{const h=p.risk/100*c.height;
 x.fillStyle=p.risk>=70?'#ff5d73':p.risk>=40?'#ff9f43':p.risk>=15?'#ffd166':'#35d0ba';
 x.fillRect(i*w+3,c.height-h,Math.max(w-6,4),h);});}
$('#export').onclick=async()=>{const d=await (await fetch('/api/history')).json();
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(d,null,2)],{type:'application/json'}));a.download='miranda-qr-guard-historico.json';a.click()};
$('#clear').onclick=async()=>{await fetch('/api/history',{method:'DELETE'});refresh()};

$('#foot').onclick=async()=>{const username=$('#user').value.trim(),consent=$('#consent').checked;
 if(!username)return alert('Informe seu username.');
 if(!consent)return alert('Confirme que o username e seu ou autorizado.');
 const r=await fetch('/api/footprint',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username,consent})});
 const d=await r.json();const o=$('#footout');
 if(!r.ok){o.innerHTML=`<p>${esc(d.error||'Nao foi possivel gerar.')}</p>`;return}
 o.innerHTML=`<p><b>@${esc(d.username)}</b> · ${d.summary.platform_links} links · scraping: nao · plataformas acessadas pelo app: nao</p>
 <div class="grid">${d.links.map(l=>`<div class="ev info"><b>${esc(l.platform)}</b> <small>${esc(l.category)}</small><br><a href="${esc(l.url)}" target="_blank" rel="noopener noreferrer">${esc(l.url)}</a><br><small>${esc(l.note)}</small></div>`).join('')}</div>
 <h4>Checklist de exposicao</h4>${d.checklist.map(i=>`<label style="display:block;margin:8px 0"><input type="checkbox"> <b>[${esc(i.priority)}] ${esc(i.title)}</b><br><small>${esc(i.action)}</small></label>`).join('')}
 <h4>Avisos</h4><ul>${d.warnings.map(w=>`<li>${esc(w)}</li>`).join('')}</ul>`;};
refresh();
</script></body></html>""".replace("__VERSION__",__version__)

MAX_BODY=65536
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _host_ok(self):
        # Anti DNS-rebinding: a rebound page arrives with the attacker Host.
        return (self.headers.get("Host") or "").split(":")[0].strip().lower() in {"127.0.0.1","localhost"}
    def _mutation_ok(self):
        # Anti CSRF: browser POST/DELETE always sends Origin; form posts are
        # cross-site. Local tools without Origin (curl) stay allowed.
        if not self._host_ok(): return False
        if self.headers.get("Sec-Fetch-Site") not in (None,"same-origin","none"): return False
        origin=self.headers.get("Origin")
        if not origin: return True
        u=urlparse(origin)
        return u.scheme=="http" and u.hostname in {"127.0.0.1","localhost"}
    def _security_headers(self):
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Security-Policy","default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
    def send_json(self,obj,code=200):
        b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(code)
        self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Content-Length",str(len(b)));self._security_headers();self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if not self._host_ok(): return self.send_json({"error":"somente acesso local"},403)
        if self.path=="/":
            b=HTML.encode();self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(b)));self._security_headers();self.end_headers();self.wfile.write(b)
        elif self.path=="/api/history":
            items=load();self.send_json({"items":items,"stats":stats(items),"version":__version__})
        elif self.path=="/api/status": self.send_json({"ok":True,"version":__version__,"opens_links":False,"footprint_mode":"links_only_manual_review","scraping":False})
        else: self.send_json({"error":"not found"},404)
    def do_POST(self):
        if not self._mutation_ok(): return self.send_json({"error":"somente acesso local"},403)
        if self.path not in ("/api/analyze","/api/footprint"): return self.send_json({"error":"not found"},404)
        if not (self.headers.get("Content-Type") or "").startswith("application/json"):
            return self.send_json({"error":"content-type deve ser application/json"},415)
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n<0 or n>MAX_BODY: return self.send_json({"error":"corpo grande demais"},413)
            data=json.loads(self.rfile.read(n) or b"{}")
        except Exception: return self.send_json({"error":"json invalido"},400)
        if self.path=="/api/footprint":
            try: return self.send_json(audit_footprint(str(data.get("username","")),consent=data.get("consent") is True,answers=data.get("answers") if isinstance(data.get("answers"),dict) else None))
            except PermissionError as e: return self.send_json({"error":str(e)},403)
            except ValueError as e: return self.send_json({"error":str(e)},400)
        result=analyze(str(data.get("text",""))); record(result); self.send_json(result)
    def do_DELETE(self):
        if not self._mutation_ok(): return self.send_json({"error":"somente acesso local"},403)
        if self.path=="/api/history":
            with LOCK: save([])
            return self.send_json({"ok":True})
        self.send_json({"error":"not found"},404)

def serve(port=8771, open_browser=True):
    for p in range(port,port+10):
        try: srv=ThreadingHTTPServer(("127.0.0.1",p),H); break
        except OSError: continue
    else: raise RuntimeError("sem porta livre")
    url=f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"Miranda QR Guard v{__version__} em {url} (Ctrl+C para parar)")
    if open_browser:
        threading.Timer(0.6,lambda:webbrowser.open(url)).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
