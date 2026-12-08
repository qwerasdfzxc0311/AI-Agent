import os
import json
import subprocess
from datetime import datetime
from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup

class ToolRegistry:
    def __init__(self):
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
            "get_time": self.get_time,
            "calculator": self.calculator,
            "add_knowledge": self.add_knowledge,
            "get_knowledge": self.get_knowledge,
        }

    def get_tools_description(self) -> str:
        desc = {
            "web_search": "Internetdan qidirish. Input: {\"query\": \"so‘rov\"}",
            "browse_page": "Berilgan URL dagi sahifani o‘qish. Input: {\"url\": \"https://...\"}",
            "run_python": "Python kodini bajarish. Input: {\"code\": \"kod\"}",
            "run_terminal": "Terminal buyrug‘ini bajarish (xavfsiz). Input: {\"command\": \"ls -la\"}",
            "read_file": "Faylni o‘qish. Input: {\"path\": \"fayl.py\"}",
            "write_file": "Faylga yozish (ustidan yozadi). Input: {\"path\": \"fayl.py\", \"content\": \"kod\"}",
            "append_file": "Fayl oxiriga qo‘shish. Input: {\"path\": \"fayl.py\", \"content\": \"kod\"}",
            "list_dir": "Papkani ko‘rish. Input: {\"path\": \".\"}",
            "make_dir": "Yangi papka yaratish. Input: {\"path\": \"yangi_papka\"}",
            "get_time": "Hozirgi sana va vaqt. Input: {}",
            "calculator": "Matematik ifodani hisoblash. Input: {\"expression\": \"2+2*10\"}",
            "add_knowledge": "Bilim bazasiga yangi fakt qo‘shish. Input: {\"fact\": \"matn\"}",
            "get_knowledge": "Bilim bazasini o‘qish. Input: {}",
        }
        return "\n".join(f"- {k}: {v}" for k, v in desc.items())

    def execute(self, name: str, params: dict) -> str:
        if name not in self.tools:
            return f"Xato: '{name}' degan tool yo‘q. Mavjud tool’lar: {', '.join(self.tools.keys())}"
        try:
            return str(self.tools[name](**params))
        except TypeError as e:
            return f"Parametr xatosi: {e}. To‘g‘ri parametrlarni yuboring."
        except Exception as e:
            return f"Tool xatosi: {str(e)}"

    def web_search(self, query: str) -> str:
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=6))
            if not results:
                return "Hech narsa topilmadi."
            return "\n\n".join(f"• {r['title']}\n  {r['href']}\n  {r['body'][:300]}" for r in results)
        except Exception as e:
            return f"Qidiruv xatosi: {e}"

    def browse_page(self, url: str) -> str:
        try:
            r = requests.get(url, timeout=12, headers={"User-Agent": "Mozilla/5.0"})
            soup = BeautifulSoup(r.text, "html.parser")
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()
            text = soup.get_text(separator="\n", strip=True)
            return text[:5000]
        except Exception as e:
            return f"Sahifani o‘qib bo‘lmadi: {e}"

    def run_python(self, code: str) -> str:
        try:
            # Xavfsizroq muhit
            safe_builtins = {
                "print": print, "len": len, "str": str, "int": int, "float": float,
                "list": list, "dict": dict, "range": range, "sum": sum, "min": min, "max": max,
                "abs": abs, "round": round, "sorted": sorted, "enumerate": enumerate,
                "zip": zip, "map": map, "filter": filter, "True": True, "False": False, "None": None
            }
            local_vars = {}
            exec(code, {"__builtins__": safe_builtins}, local_vars)
            # Natijani qaytarish
            if local_vars:
                return "Natija:\n" + "\n".join(f"{k} = {v}" for k, v in local_vars.items() if not k.startswith("_"))
            return "Kod muvaffaqiyatli bajarildi (chiqish yo‘q)."
        except Exception as e:
            return f"Python xatosi: {type(e).__name__}: {e}"

    def run_terminal(self, command: str) -> str:
        dangerous = ["rm -rf", "mkfs", "dd if=", ":(){", "shutdown", "reboot", "> /dev/", "chmod -R 777 /"]
        cmd_lower = command.lower()
        if any(d in cmd_lower for d in dangerous):
            return "Xavfli buyruq bloklandi!"
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True, timeout=45
            )
            output = (result.stdout + result.stderr).strip()
            return output[:4000] if output else "Buyruq bajarildi (chiqish yo‘q)."
        except subprocess.TimeoutExpired:
            return "Buyruq vaqti tugadi (45 soniya)."
        except Exception as e:
            return f"Terminal xatosi: {e}"

    def read_file(self, path: str) -> str:
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            return content[:8000] if len(content) > 8000 else content
        except Exception as e:
            return f"Faylni o‘qib bo‘lmadi: {e}"

    def write_file(self, path: str, content: str) -> str:
        try:
            # Papkani avtomatik yaratish
            dir_name = os.path.dirname(path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"Fayl muvaffaqiyatli yozildi: {path}"
        except Exception as e:
            return f"Yozish xatosi: {e}"

    def append_file(self, path: str, content: str) -> str:
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(content)
            return f"Fayl oxiriga qo‘shildi: {path}"
        except Exception as e:
            return f"Qo‘shish xatosi: {e}"

    def list_dir(self, path: str = ".") -> str:
        try:
            items = os.listdir(path)
            if not items:
                return "Papka bo‘sh."
            result = []
            for item in sorted(items):
                full = os.path.join(path, item)
                typ = "📁" if os.path.isdir(full) else "📄"
                result.append(f"{typ} {item}")
            return "\n".join(result)
        except Exception as e:
            return f"Xato: {e}"

    def make_dir(self, path: str) -> str:
        try:
            os.makedirs(path, exist_ok=True)
            return f"Papka yaratildi: {path}"
        except Exception as e:
            return f"Xato: {e}"

    def get_time(self) -> str:
        now = datetime.now()
        return now.strftime("%Y-%m-%d %H:%M:%S") + f" (Hafta kuni: {now.strftime('%A')})"

    def calculator(self, expression: str) -> str:
        try:
            allowed = {"__builtins__": None}
            result = eval(expression, allowed)
            return str(result)
        except Exception as e:
            return f"Hisoblash xatosi: {e}"

    def add_knowledge(self, fact: str) -> str:
        try:
            os.makedirs("knowledge", exist_ok=True)
            with open("knowledge/base.md", "a", encoding="utf-8") as f:
                f.write(f"\n- {fact.strip()}\n")
            return "Bilim bazasiga muvaffaqiyatli qo‘shildi."
        except Exception as e:
            return f"Xato: {e}"

    def get_knowledge(self) -> str:
        try:
            with open("knowledge/base.md", "r", encoding="utf-8") as f:
                return f.read()[:6000]
        except Exception as e:
            return f"Bilim bazasini o‘qib bo‘lmadi: {e}"
