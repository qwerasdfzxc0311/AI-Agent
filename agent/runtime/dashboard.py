"""Loopback-only dashboard and asynchronous task/approval broker."""
from __future__ import annotations
import json, secrets, threading, time, os
from types import SimpleNamespace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

class TaskManager:
    def __init__(self, engine, approval_ttl: int = 180):
        self.engine, self.approval_ttl = engine, approval_ttl
        self.lock = threading.RLock()
        self.tasks: dict[str, dict[str, Any]] = {}
        self.approvals: dict[str, dict[str, Any]] = {}

    def submit(self, request: str) -> str:
        if not isinstance(request, str) or not request.strip() or len(request) > 8000:
            raise ValueError("Task must contain 1..8000 characters")
        task_id = secrets.token_urlsafe(12)
        with self.lock:
            self.tasks[task_id] = {"id": task_id, "state": "QUEUED", "request": request,
                                   "created_at": time.time(), "result": None, "error": None}
        threading.Thread(target=self._run, args=(task_id, request), daemon=True).start()
        return task_id

    def _run(self, task_id, request):
        with self.lock:
            self.tasks[task_id]["state"] = "RUNNING"
        try:
            result = self.engine.run(
                request,
                approve_plan=lambda plan: (
                    self.request_approval(
                        SimpleNamespace(name="plan.review"),
                        {"goal": plan.goal, "steps": [step.to_dict() for step in plan.steps]}
                    ) if any(step.risk in {"NETWORK_OR_GIT", "HIGH_IMPACT"} for step in plan.steps)
                    else True
                ),
                approve_action=self.request_approval,
            )
            with self.lock:
                self.tasks[task_id]["state"] = result.get("state", "UNKNOWN")
                self.tasks[task_id]["result"] = result
        except Exception as exc:
            with self.lock:
                self.tasks[task_id]["state"] = "ERROR"
                self.tasks[task_id]["error"] = type(exc).__name__ + ": " + str(exc)[:500]

    def request_approval(self, spec, parameters):
        approval_id, event = secrets.token_urlsafe(12), threading.Event()
        record = {"id": approval_id, "tool": spec.name, "arguments": parameters,
                  "created_at": time.time(), "status": "PENDING", "approved": False,
                  "_event": event}
        with self.lock:
            self.approvals[approval_id] = record
        event.wait(self.approval_ttl)
        with self.lock:
            current = self.approvals.get(approval_id)
            if not current or current["status"] != "APPROVED":
                if current:
                    current["status"] = "EXPIRED" if not event.is_set() else "DENIED"
                return False
            return True

    def decide(self, approval_id, approved):
        with self.lock:
            record = self.approvals.get(approval_id)
            if not record or record["status"] != "PENDING":
                return False
            record["status"], record["approved"] = ("APPROVED" if approved else "DENIED"), bool(approved)
            record["_event"].set()
            return True

    def snapshot(self):
        with self.lock:
            tasks = [{k:v for k,v in row.items()} for row in self.tasks.values()]
            approvals = [{k:v for k,v in row.items() if not k.startswith("_")}
                         for row in self.approvals.values() if row["status"] == "PENDING"]
        return {"tasks": tasks[-50:], "approvals": approvals[-20:]}

    def task(self, task_id):
        with self.lock:
            row = self.tasks.get(task_id)
            return dict(row) if row else None

_HTML = r"""<!doctype html><html lang="uz"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Universal Agent</title>
<style>
:root{color-scheme:dark;font:15px system-ui;background:#0b1020;color:#e8edf8}
body{margin:0 auto;max-width:1100px;padding:24px}h1{font-size:25px;margin:0}
.sub{color:#9eabc4;margin:6px 0 22px}.panel{background:#151d31;border:1px solid #293653;border-radius:12px;padding:16px;margin:14px 0}
textarea{width:100%;box-sizing:border-box;min-height:100px;background:#0e1628;color:#fff;border:1px solid #344565;border-radius:8px;padding:12px}
button{background:#315cbb;color:white;border:0;border-radius:8px;padding:10px 15px;margin:6px 5px 0 0;cursor:pointer}
button.deny{background:#4a5368}pre{white-space:pre-wrap;overflow-wrap:anywhere;color:#c6d4ef}
.item{border-top:1px solid #293653;padding:12px 0}.muted{color:#9eabc4}.pill{font-size:12px;border:1px solid #52617d;border-radius:20px;padding:3px 8px}
</style></head><body><h1>Universal AI Agent</h1>
<div class="sub">Mahalliy boshqaruv paneli · faqat 127.0.0.1 manzilida ishlaydi</div>
<div class="panel"><h3>Yangi vazifa</h3><textarea id="request" placeholder="Masalan: workspace ichida Python loyiha yarat, test yoz va ishga tushir."></textarea><br>
<button onclick="submitTask()">Vazifani bajarish</button><span id="message" class="muted"></span></div>
<div class="panel"><h3>Tasdiq talab qilayotgan amallar</h3><div id="approvals" class="muted">Hozircha yo‘q.</div></div>
<div class="panel"><h3>Vazifalar</h3><div id="tasks" class="muted">Vazifalar yo‘q.</div></div>
<div class="panel"><h3>Vositalar</h3><div id="tools" class="muted">Yuklanmoqda…</div></div>
<script>
const TOKEN=__TOKEN__;
async function api(path,method='GET',body=null){
 const r=await fetch(path,{method,headers:{'Authorization':'Bearer '+TOKEN,'Content-Type':'application/json'},body:body?JSON.stringify(body):null});
 const d=await r.json();if(!r.ok)throw Error(d.error||r.statusText);return d;
}
async function submitTask(){const v=document.getElementById('request').value.trim();if(!v)return;
 document.getElementById('message').textContent=' Qabul qilinmoqda…';
 try{const d=await api('/api/tasks','POST',{request:v});document.getElementById('message').textContent=' Vazifa: '+d.task_id;document.getElementById('request').value='';refresh();}
 catch(e){document.getElementById('message').textContent=' Xato: '+e.message;}}
async function decide(id,approved){try{await api('/api/approvals/'+encodeURIComponent(id),'POST',{approved});refresh();}catch(e){alert(e.message);}}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
async function refresh(){try{const d=await api('/api/state');
 document.getElementById('approvals').innerHTML=d.approvals.length?d.approvals.map(a=>'<div class="item"><b>'+esc(a.tool)+'</b><pre>'+esc(JSON.stringify(a.arguments,null,2))+'</pre><button onclick="decide(\''+esc(a.id)+'\',true)">Bir martalik ruxsat</button><button class="deny" onclick="decide(\''+esc(a.id)+'\',false)">Rad etish</button></div>').join(''):'Hozircha yo‘q.';
 document.getElementById('tasks').innerHTML=d.tasks.length?d.tasks.slice().reverse().map(t=>'<div class="item"><span class="pill">'+esc(t.state)+'</span><div>'+esc(t.request)+'</div><pre>'+esc(JSON.stringify(t.result||t.error||'',null,2))+'</pre></div>').join(''):'Vazifalar yo‘q.';
 }catch(e){document.getElementById('message').textContent=' Aloqa xatosi: '+e.message;}}
async function init(){try{const d=await api('/api/tools');document.getElementById('tools').innerHTML=d.tools.map(t=>'<div class="item"><b>'+esc(t.name)+'</b> · '+esc(t.risk)+'<div class="muted">'+esc(t.description)+'</div></div>').join('');}catch(e){document.getElementById('tools').textContent=e.message;}refresh();setInterval(refresh,3000);}
init();
</script></body></html>"""

def create_server(engine, host="127.0.0.1", port=8765):
    if host not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("Dashboard is loopback-only; remote binding is disabled")
    token = secrets.token_urlsafe(32)
    manager = TaskManager(engine, approval_ttl=int(os.getenv("AGENT_APPROVAL_TTL_SECONDS", "300")))
    class Handler(BaseHTTPRequestHandler):
        server_version = "UniversalAgentDashboard/1"
        def log_message(self, fmt, *args): return
        def _json(self, status, value):
            payload = json.dumps(value, ensure_ascii=False).encode("utf-8")
            self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
            self.send_header("Content-Length",str(len(payload))); self.send_header("Cache-Control","no-store")
            self.end_headers(); self.wfile.write(payload)
        def _authorized(self):
            return secrets.compare_digest(self.headers.get("Authorization",""),"Bearer "+token)
        def _body(self):
            size=int(self.headers.get("Content-Length","0"))
            if size<2 or size>12000: raise ValueError("Invalid request body size")
            value=json.loads(self.rfile.read(size))
            if not isinstance(value,dict): raise ValueError("JSON object required")
            return value
        def do_GET(self):
            path=urlparse(self.path).path
            if path=="/":
                html=_HTML.replace("__TOKEN__",json.dumps(token)).encode("utf-8")
                self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
                self.send_header("Content-Length",str(len(html))); self.send_header("Cache-Control","no-store")
                self.end_headers(); self.wfile.write(html); return
            if not self._authorized(): self._json(401,{"error":"Unauthorized"}); return
            if path=="/api/state": self._json(200,manager.snapshot())
            elif path=="/api/tools": self._json(200,{"tools":engine.gateway.describe()})
            elif path=="/api/health": self._json(200,{"ok":True,"workspace":str(engine.workspace)})
            else: self._json(404,{"error":"Not found"})
        def do_POST(self):
            if not self._authorized(): self._json(401,{"error":"Unauthorized"}); return
            path=urlparse(self.path).path
            try:
                body=self._body()
                if path=="/api/tasks":
                    task_id=manager.submit(body.get("request")); self._json(202,{"task_id":task_id,"state":"QUEUED"})
                elif path.startswith("/api/approvals/"):
                    approved=body.get("approved")
                    if not isinstance(approved,bool): raise ValueError("approved must be boolean")
                    if not manager.decide(path.rsplit("/",1)[-1],approved): self._json(409,{"error":"Approval is no longer pending"})
                    else: self._json(200,{"ok":True,"approved":approved})
                else: self._json(404,{"error":"Not found"})
            except (ValueError,json.JSONDecodeError) as exc: self._json(400,{"error":str(exc)[:300]})
    server=ThreadingHTTPServer((host,port),Handler); server.daemon_threads=True
    return server,token,manager
