#!/usr/bin/env python3
"""Papai Edital — Fly.io Hack-mas agent.
Lives on a Sprite, reads GitHub through the Sprites connector
(token never enters the Sprite), triages concursos-br-data issues/PRs
and flags Brazilian exam notices closing soon. Stdlib only.
"""
import json, os, subprocess, urllib.request, urllib.error
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

REPO = os.environ.get("WATCH_REPO", "brennoaugustopersonal/concursos-br-data")
PORT = int(os.environ.get("PORT", "8080"))

def gateway_base():
    env = os.environ.get("GITHUB_GATEWAY_BASE_URL")
    if env: return env.rstrip("/")
    try:
        out = subprocess.run(["sprite-env","connectors","find","github"],
                             capture_output=True, text=True, timeout=10)
        data = json.loads(out.stdout)
        return data["connector"]["gateway_base_url"].rstrip("/")
    except Exception: pass
    return None

def gh(path):
    base = gateway_base()
    if not base: return None, "connector-not-found"
    req = urllib.request.Request(base+path, headers={"Accept":"application/vnd.github+json","User-Agent":"papai-edital"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read()), "ok"
    except Exception as e:
        return None, str(e)[:200]

def urgency(deadline, today=None):
    today = today or date.today()
    try: d = datetime.strptime(deadline, "%Y-%m-%d").date()
    except Exception: return None
    days = (d-today).days
    if days < 0: return ("closed", days)
    if days <= 7: return ("urgent", days)
    if days <= 30: return ("soon", days)
    return ("open", days)

def report():
    issues, st = gh(f"/repos/{REPO}/issues?state=open&per_page=20")
    items = []
    if isinstance(issues, list):
        for i in issues:
            items.append({"number":i.get("number"),"title":i.get("title"),
                          "pr": "pull_request" in i,
                          "labels":[l.get("name") for l in i.get("labels",[])],
                          "url":i.get("html_url")})
    return {"agent":"Papai Edital","repo":REPO,"connector":st,
            "open_items":items,"generated":datetime.now().isoformat(timespec="seconds")}

PAGE = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Papai Edital 🎄</title><style>
body{font-family:system-ui;background:repeating-linear-gradient(45deg,#7a0c0c 0 40px,#0c5a2a 40px 80px);color:#fff;margin:0;padding:24px}
.card{background:#fff8e6;color:#222;border:6px dashed #c00;border-radius:24px;max-width:760px;margin:auto;padding:28px;box-shadow:0 10px 40px #0008}
h1{margin:0;font-size:42px}.tag{background:#c00;color:#fff;padding:4px 10px;border-radius:999px}
li{margin:10px 0}a{color:#0c5a2a;font-weight:700}pre{background:#222;color:#9f9;padding:14px;border-radius:12px;overflow:auto}
</style></head><body><div class="card">
<h1>🎅 Papai Edital</h1><p><span class="tag">Hack-mas</span> Agente pessoal no Sprite que vigia o
<b>concursos-br-data</b> pelo conector GitHub — sem token dentro do Sprite — e separa
issue de PR para o mantenedor responder rápido e atrair contribuidores.</p>
<div id="out">Carregando triagem…</div></div>
<script>fetch('/api/report').then(r=>r.json()).then(d=>{
let h='<p>Conector: <b>'+d.connector+'</b> · itens abertos: <b>'+d.open_items.length+'</b></p><ul>';
for(const i of d.open_items)h+='<li>'+(i.pr?'🔀 PR':'📌 Issue')+' #'+i.number+' <a href="'+i.url+'">'+i.title+'</a> '+(i.labels.join(', '))+'</li>';
document.getElementById('out').innerHTML=h+'</ul><pre>'+JSON.stringify(d,null,2)+'</pre>';
}).catch(e=>out.textContent=e)</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/report"):
            body=json.dumps(report(),ensure_ascii=False).encode(); ct="application/json"
        elif self.path.startswith("/health"):
            body=b'{"ok":true}'; ct="application/json"
        else:
            body=PAGE.encode(); ct="text/html; charset=utf-8"
        self.send_response(200); self.send_header("Content-Type",ct)
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self,*a): pass

if __name__=="__main__":
    print(f"Papai Edital on :{PORT} repo={REPO}",flush=True)
    HTTPServer(("0.0.0.0",PORT),H).serve_forever()
