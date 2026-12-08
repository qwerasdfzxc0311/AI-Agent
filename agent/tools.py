import os
import subprocess
import sys
from datetime import datetime

SAFE_BUILTINS = {
    "print": print, "len": len, "str": str, "int": int, "float": float,
    "list": list, "dict": dict, "set": set, "tuple": tuple, "range": range,
    "sum": sum, "min": min, "max": max, "abs": abs, "round": round,
    "sorted": sorted, "enumerate": enumerate, "zip": zip, "map": map,
    "filter": filter, "True": True, "False": False, "None": None,
    "isinstance": isinstance, "repr": repr,
}

DANGEROUS = (
    "rm -rf", "mkfs", "dd if=", ":(){", "shutdown", "reboot", "poweroff",
    "> /dev/", "chmod -r 777 /",
)


class ToolRegistry:
    def __init__(self, memory=None):
        self.memory = memory
        self.tools = {
            "web_search": self.web_search,
            "browse_page": self.browse_page,
            "run_python": self.run_python,
            "run_file": self.run_file,
            "py_compile": self.py_compile,
            "run_terminal": self.run_terminal,
            "read_file": self.read_file,
            "write_file": self.write_file,
            "edit_file": self.edit_file,
            "append_file": self.append_file,
            "list_dir": self.list_dir,
            "make_dir": self.make_dir,
            "search_files": self.search_files,
            "scaffold_project": self.scaffold_project,
            "git_status": self.git_status,
            "git_diff": self.git_diff,
            "git_commit": self.git_commit,
            "get_time": self.get_time,
            "calculator": self.calculator,
            "add_knowledge": self.add_knowledge,
            "get_knowledge": self.get_knowledge,
            "remember": self.remember,
        }

    def get_tools_description(self) -> str:
        lines = [
            '- web_search: {"query": "matn"}',
            '- browse_page: {"url": "https://..."}',
            '- run_python: {"code": "python kodi"}',
            '- run_file: {"path": "main.py", "args": "report"}',
            '- py_compile: {"path": "main.py"}',
            '- read_file: {"path": "fayl", "start": 1, "end": 220}',
            '- run_terminal: {"command": "ls"}',
            '- write_file: {"path": "fayl", "content": "matn"}',
            '- edit_file: {"path": "fayl", "old": "eski", "new": "yangi"}',
            '- append_file: {"path": "fayl", "content": "matn"}',
            '- list_dir: {"path": "."}',
            '- make_dir: {"path": "papka"}',
            '- search_files: {"path": ".", "query": "soz"}',
            '- scaffold_project: {"name": "myapp", "kind": "todo|calculator|flask|script|notes|finance"}',
            '- git_status: {}',
            '- git_diff: {}',
            '- git_commit: {"message": "xabar", "paths": ["projects/app/main.py"]}',
            '- get_time: {}',
            '- calculator: {"expression": "2+2"}',
            '- add_knowledge: {"fact": "matn"}',
            '- get_knowledge: {}',
            '- remember: {"fact": "eslab qol"}',
        ]
        return "\n".join(lines)

    def execute(self, name: str, params: dict) -> str:
        fn = self.tools.get(name)
        if fn is None:
            return "Noma'lum tool: " + name
        if not isinstance(params, dict):
            return "Parametrlar JSON obyekt bo'lishi kerak"
        try:
            return str(fn(**params))
        except TypeError as e:
            return "Parametr xatosi: " + str(e)
        except Exception as e:
            return "Tool xatosi: " + type(e).__name__ + ": " + str(e)

    def web_search(self, query: str) -> str:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        if not results:
            return "Topilmadi"
        parts = []
        for r in results:
            parts.append(r.get("title", "") + "\n" + r.get("href", "") + "\n" + r.get("body", "")[:280])
        return "\n\n".join(parts)

    def browse_page(self, url: str) -> str:
        import requests
        from bs4 import BeautifulSoup
        if not str(url).startswith(("http://", "https://")):
            return "Faqat http yoki https URL"
        r = requests.get(url, timeout=12, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(r.text, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)[:5000]

    def run_python(self, code: str) -> str:
        local = {}
        exec(code, {"__builtins__": SAFE_BUILTINS}, local)
        shown = {k: v for k, v in local.items() if not k.startswith("_")}
        return "Natija:\n" + repr(shown) if shown else "Kod bajarildi"

    def run_file(self, path: str, args: str = "") -> str:
        import shlex
        if not str(path).endswith(".py"):
            return "Faqat .py fayl"
        if not os.path.isfile(path):
            return "Fayl yo'q: " + path
        folder = os.path.dirname(os.path.abspath(path)) or "."
        cmd = [sys.executable, os.path.abspath(path)] + shlex.split(args or "")
        result = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, timeout=30)
        out = (result.stdout + result.stderr).strip()
        return (out[:4000] if out else "Chiqish yo'q") + "\nexit=" + str(result.returncode)

    def run_terminal(self, command: str) -> str:
        low = command.lower()
        if any(d in low for d in DANGEROUS):
            return "Xavfli buyruq bloklandi"
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=40)
        out = (result.stdout + result.stderr).strip()
        return (out[:4000] if out else "Bajarildi") + "\nexit=" + str(result.returncode)

    def read_file(self, path: str, start: int = 1, end: int = 220) -> str:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        start_i = max(int(start), 1)
        end_i = max(start_i, int(end))
        chunk = lines[start_i - 1:end_i]
        body = "".join(chunk)
        return "satr " + str(start_i) + "-" + str(start_i + len(chunk) - 1) + " / " + str(len(lines)) + "\n" + body[:8000]

    def py_compile(self, path: str) -> str:
        import py_compile
        py_compile.compile(path, doraise=True)
        return "sintaksis OK: " + path

    def write_file(self, path: str, content: str) -> str:
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return "Yozildi: " + path + " (" + str(len(content)) + " belgi)"

    def edit_file(self, path: str, old: str, new: str) -> str:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        count = text.count(old)
        if count == 0:
            return "Eski matn topilmadi"
        if count > 1:
            return "Eski matn " + str(count) + " marta bor. Uzunroq parcha bering"
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace(old, new, 1))
        return "Tahrirlandi: " + path

    def append_file(self, path: str, content: str) -> str:
        with open(path, "a", encoding="utf-8") as f:
            f.write(content)
        return "Qo'shildi: " + path

    def list_dir(self, path: str = ".") -> str:
        names = sorted(os.listdir(path))
        if not names:
            return "Bo'sh"
        lines = []
        for name in names:
            kind = "dir" if os.path.isdir(os.path.join(path, name)) else "file"
            lines.append(kind + " " + name)
        return "\n".join(lines)

    def make_dir(self, path: str) -> str:
        os.makedirs(path, exist_ok=True)
        return "Papka: " + path

    def search_files(self, query: str, path: str = ".") -> str:
        hits = []
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in (".git", "venv", "__pycache__", ".venv")]
            for name in files:
                if not name.endswith((".py", ".md", ".txt", ".json", ".env.example")):
                    continue
                full = os.path.join(root, name)
                try:
                    with open(full, "r", encoding="utf-8") as f:
                        text = f.read()
                except OSError:
                    continue
                if query.lower() in text.lower() or query.lower() in name.lower():
                    hits.append(full)
                if len(hits) >= 30:
                    return "\n".join(hits)
        return "\n".join(hits) if hits else "Topilmadi"

    def scaffold_project(self, name: str, kind: str = "script") -> str:
        safe = "".join(ch for ch in name if ch.isalnum() or ch in "-_") or "app"
        root = os.path.join("projects", safe)
        os.makedirs(root, exist_ok=True)
        kind = (kind or "script").lower()
        extra = ""
        if kind == "todo":
            code = TODO
        elif kind == "calculator":
            code = CALC
        elif kind == "flask":
            code = FLASK
            extra = "flask>=3.0.0\n"
        elif kind == "notes":
            code = NOTES
        elif kind == "finance":
            return self._write_finance(root, safe)
        else:
            code = SCRIPT.replace("APPNAME", safe)
        with open(os.path.join(root, "main.py"), "w", encoding="utf-8") as f:
            f.write(code)
        with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as f:
            f.write("# " + safe + "\n\nIshga tushirish: python main.py\n")
        if extra:
            with open(os.path.join(root, "requirements.txt"), "w", encoding="utf-8") as f:
                f.write(extra)
        return "Loyiha yaratildi: " + root + " (" + kind + ")"

    def _write_finance(self, root: str, safe: str) -> str:
        src = os.path.join(os.path.dirname(__file__), "blueprints", "finance")
        if not os.path.isdir(src):
            return "finance shabloni topilmadi"
        for dirpath, dirnames, filenames in os.walk(src):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for name in filenames:
                if name.endswith(".db") or name.endswith(".pyc"):
                    continue
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, src)
                dest = os.path.join(root, rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(full, "r", encoding="utf-8") as f:
                    content = f.read().replace("{name}", safe)
                with open(dest, "w", encoding="utf-8") as f:
                    f.write(content)
        return "Moliya prototipi: " + root + " | python main.py report"

    def _git(self, args):
        result = subprocess.run(["git"] + args, capture_output=True, text=True, timeout=30)
        out = (result.stdout + result.stderr).strip()
        return (out[:3000] if out else "ok") + "\nexit=" + str(result.returncode)

    def git_status(self) -> str:
        return self._git(["status", "--short"])

    def git_diff(self) -> str:
        return self._git(["diff", "--stat"])

    def git_commit(self, message: str, paths: list) -> str:
        if not message or not str(message).strip():
            return "Commit xabari kerak"
        if not isinstance(paths, list) or not paths:
            return "paths ro'yxati kerak"
        clean = []
        for p in paths:
            text = str(p)
            base = os.path.basename(text)
            if base == ".env" or text.endswith(".env") or "memory.json" in text:
                return "Maxfiy yoki xotira faylini commit qilib bo'lmaydi: " + text
            clean.append(text)
        add = self._git(["add", "--"] + clean)
        if "exit=0" not in add.splitlines()[-1]:
            return add
        return self._git(["commit", "-m", message])

    def get_time(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def calculator(self, expression: str) -> str:
        if len(expression) > 200:
            return "Ifoda juda uzun"
        return str(eval(expression, {"__builtins__": {}}, {}))

    def add_knowledge(self, fact: str) -> str:
        os.makedirs("knowledge", exist_ok=True)
        with open("knowledge/learned.md", "a", encoding="utf-8") as f:
            f.write("- " + fact.strip() + "\n")
        return "Bilim qo'shildi: knowledge/learned.md"

    def get_knowledge(self) -> str:
        chunks = []
        for name in ("base.md", "recipes.md", "patterns.md", "large_projects.md", "learned.md"):
            path = os.path.join("knowledge", name)
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    chunks.append("# " + name + "\n" + f.read()[:1800])
        return "\n\n".join(chunks)[:6000] if chunks else "Bilim yo'q"

    def remember(self, fact: str) -> str:
        if self.memory is not None:
            self.memory.add_fact(fact.strip())
            return "Xotiraga yozildi"
        return "Xotira ulanmagan"


TODO = """import json, os
FILE = \"todos.json\"

def load():
    if not os.path.exists(FILE):
        return []
    with open(FILE, encoding=\"utf-8\") as f:
        return json.load(f)

def save(items):
    with open(FILE, \"w\", encoding=\"utf-8\") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

def main():
    items = load()
    while True:
        cmd = input(\"add/list/done/quit> \").strip()
        if cmd == \"quit\":
            break
        if cmd == \"list\":
            for i, it in enumerate(items):
                mark = \"x\" if it[\"done\"] else \" \"
                print(f\"[{mark}] {i} {it['text']}\")
        elif cmd.startswith(\"add \"):
            items.append({\"text\": cmd[4:], \"done\": False})
            save(items)
        elif cmd.startswith(\"done \"):
            items[int(cmd[5:])][\"done\"] = True
            save(items)

if __name__ == \"__main__\":
    main()
\"\"\"
