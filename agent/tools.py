import os
import subprocess
from datetime import datetime

import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS

SAFE_BUILTINS = {
    "print": print,
    "len": len,
    "str": str,
    "int": int,
    "float": float,
    "list": list,
    "dict": dict,
    "set": set,
    "tuple": tuple,
    "range": range,
    "sum": sum,
    "min": min,
    "max": max,
    "abs": abs,
    "round": round,
    "sorted": sorted,
    "enumerate": enumerate,
    "zip": zip,
    "map": map,
    "filter": filter,
    "True": True,
    "False": False,
    "None": None,
    "isinstance": isinstance,
    "repr": repr,
}

DANGEROUS = (
    "rm -rf",
    "mkfs",
    "dd if=",
    ":(){",
    "shutdown",
    "reboot",
    "poweroff",
    "> /dev/",
    "chmod -r 777 /",
)


class ToolRegistry:
    def __init__(self, memory=None):
        self.memory = memory
        self.tools = {
            "web_search": self.web_search,
            "browse_page": self.browse_page,
            "run_python": self.run_python,
            "run_terminal": self.run_terminal,
            "read_file": self.read_file,
            "write_file": self.write_file,
            "append_file": self.append_file,
            "list_dir": self.list_dir,
            "make_dir": self.make_dir,
            "search_files": self.search_files,
            "scaffold_project": self.scaffold_project,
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
            '- run_terminal: {"command": "ls"}',
            '- read_file: {"path": "fayl"}',
            '- write_file: {"path": "fayl", "content": "matn"}',
            '- append_file: {"path": "fayl", "content": "matn"}',
            '- list_dir: {"path": "."}',
            '- make_dir: {"path": "papka"}',
            '- search_files: {"path": ".", "query": "soz"}',
            '- scaffold_project: {"name": "myapp", "kind": "todo|calculator|flask|script"}',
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
            return "Tool xatosi: " + str(e)

    def web_search(self, query: str) -> str:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        if not results:
            return "Topilmadi"
        parts = []
        for r in results:
            parts.append(r.get("title", "") + "\n" + r.get("href", "") + "\n" + r.get("body", "")[:280])
        return "\n\n".join(parts)

    def browse_page(self, url: str) -> str:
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

    def run_terminal(self, command: str) -> str:
        low = command.lower()
        if any(d in low for d in DANGEROUS):
            return "Xavfli buyruq bloklandi"
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=40
        )
        out = (result.stdout + result.stderr).strip()
        return (out[:4000] if out else "Bajarildi") + "\nexit=" + str(result.returncode)

    def read_file(self, path: str) -> str:
        with open(path, "r", encoding="utf-8") as f:
            data = f.read()
        return data[:8000]

    def write_file(self, path: str, content: str) -> str:
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return "Yozildi: " + path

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
        if kind == "todo":
            code = (
                "import json, os\n"
                "FILE = 'todos.json'\n\n"
                "def load():\n"
                "    if not os.path.exists(FILE):\n"
                "        return []\n"
                "    with open(FILE, encoding='utf-8') as f:\n"
                "        return json.load(f)\n\n"
                "def save(items):\n"
                "    with open(FILE, 'w', encoding='utf-8') as f:\n"
                "        json.dump(items, f, ensure_ascii=False, indent=2)\n\n"
                "def main():\n"
                "    items = load()\n"
                "    while True:\n"
                "        cmd = input('add/list/done/quit> ').strip()\n"
                "        if cmd == 'quit':\n"
                "            break\n"
                "        if cmd == 'list':\n"
                "            for i, it in enumerate(items):\n"
                "                mark = 'x' if it['done'] else ' '\n"
                "                print(f'[{mark}] {i} {it[\"text\"]}')\n"
                "        elif cmd.startswith('add '):\n"
                "            items.append({'text': cmd[4:], 'done': False})\n"
                "            save(items)\n"
                "        elif cmd.startswith('done '):\n"
                "            items[int(cmd[5:])]['done'] = True\n"
                "            save(items)\n\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            )
        elif kind == "calculator":
            code = (
                "def main():\n"
                "    print('Chiqish: q')\n"
                "    while True:\n"
                "        expr = input('> ').strip()\n"
                "        if expr in ('q', 'quit'):\n"
                "            break\n"
                "        try:\n"
                "            print(eval(expr, {'__builtins__': {}}, {}))\n"
                "        except Exception as e:\n"
                "            print('Xato:', e)\n\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            )
        elif kind == "flask":
            code = (
                "from flask import Flask\n"
                "app = Flask(__name__)\n\n"
                "@app.get('/')\n"
                "def home():\n"
                "    return 'Salom'\n\n"
                "if __name__ == '__main__':\n"
                "    app.run(host='127.0.0.1', port=5000)\n"
            )
            with open(os.path.join(root, "requirements.txt"), "w", encoding="utf-8") as f:
                f.write("flask>=3.0.0\n")
        else:
            code = (
                "def main():\n"
                "    print('Salom, " + safe + "')\n\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            )
        with open(os.path.join(root, "main.py"), "w", encoding="utf-8") as f:
            f.write(code)
        with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as f:
            f.write("# " + safe + "\n\nIshga tushirish: python main.py\n")
        return "Loyiha yaratildi: " + root + " (" + kind + ")"

    def get_time(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def calculator(self, expression: str) -> str:
        return str(eval(expression, {"__builtins__": {}}, {}))

    def add_knowledge(self, fact: str) -> str:
        os.makedirs("knowledge", exist_ok=True)
        with open("knowledge/base.md", "a", encoding="utf-8") as f:
            f.write("\n- " + fact.strip() + "\n")
        return "Bilim qo'shildi"

    def get_knowledge(self) -> str:
        with open("knowledge/base.md", "r", encoding="utf-8") as f:
            return f.read()[:6000]

    def remember(self, fact: str) -> str:
        if self.memory is not None:
            self.memory.add_fact(fact.strip())
        return "Xotiraga yozildi"
