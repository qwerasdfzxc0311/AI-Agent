import os
import json
import subprocess
import platform
import socket
from datetime import datetime
from pathlib import Path
from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup

class ToolRegistry:
    def __init__(self):
        self.tools = {
            # Internet
            "web_search": self.web_search,
            "browse_page": self.browse_page,
            "http_get": self.http_get,

            # Kod va terminal
            "run_python": self.run_python,
            "run_terminal": self.run_terminal,

            # Fayl tizimi
            "read_file": self.read_file,
            "write_file": self.write_file,
            "append_file": self.append_file,
            "list_dir": self.list_dir,
            "make_dir": self.make_dir,
            "delete_file": self.delete_file,
            "file_exists": self.file_exists,
            "get_file_info": self.get_file_info,

            # Bilim va xotira
            "add_knowledge": self.add_knowledge,
            "get_knowledge": self.get_knowledge,
            "search_knowledge": self.search_knowledge,

            # Yordamchi
            "get_time": self.get_time,
            "calculator": self.calculator,
            "get_system_info": self.get_system_info,
            "json_pretty": self.json_pretty,
            "download_file": self.download_file,
        }

    def get_tools_description(self) -> str:
        desc = {
            "web_search": "Internetdan qidirish. Input: {\"query\": \"so‘rov\"}",
            "browse_page": "URL dagi sahifani o‘qish. Input: {\"url\": \"https://...\"}",
            "http_get": "Oddiy GET so‘rov. Input: {\"url\": \"https://...\"}",
            "run_python": "Python kodini bajarish. Input: {\"code\": \"kod\"}",
            "run_terminal": "Terminal buyrug‘i. Input: {\"command\": \"ls -la\"}",
            "read_file": "Faylni o‘qish. Input: {\"path\": \"fayl.py\"}",
            "write_file": "Faylga yozish (ustidan). Input: {\"path\": \"fayl.py\", \"content\": \"kod\"}",
            "append_file": "Fayl oxiriga qo‘shish. Input: {\"path\": \"fayl.py\", \"content\": \"kod\"}",
            "list_dir": "Papkani ko‘rish. Input: {\"path\": \".\"}",
            "make_dir": "Papka yaratish. Input: {\"path\": \"nom\"}",
            "delete_file": "Faylni o‘chirish. Input: {\"path\": \"fayl.txt\"}",
            "file_exists": "Fayl bormi-yo‘qmi. Input: {\"path\": \"fayl.txt\"}",
            "get_file_info": "Fayl haqida ma’lumot. Input: {\"path\": \"fayl.txt\"}",
            "add_knowledge": "Bilim bazasiga qo‘shish. Input: {\"fact\": \"matn\"}",
            "get_knowledge": "Butun bilim bazasini olish. Input: {}",
            "search_knowledge": "Bilim bazasidan qidirish. Input: {\"query\": \"so‘z\"}",
            "get_time": "Hozirgi vaqt. Input: {}",
            "calculator": "Hisoblash. Input: {\"expression\": \"2+2*10\"}",
            "get_system_info": "Tizim haqida ma’lumot. Input: {}",
            "json_pretty": "JSON ni chiroyli qilish. Input: {\"data\": \"{...}\"}",
            "download_file": "Faylni internetdan yuklab olish. Input: {\"url\": \"https://...\", \"path\": \"fayl.zip\"}",
        }
        return "\n".join(f"- {k}: {v}" for k, v in desc.items())

    def execute(self, name: str, params: dict) -> str:
        if name not in self.tools:
            return f"Xato: '{name}' tool topilmadi.\nMavjud tool’lar: {', '.join(sorted(self.tools.keys()))}"
        try:
            result = self.tools[name](**params)
            return str(result)
        except TypeError as e:
            return f"Parametr xatosi ({name}): {e}"
        except Exception as e:
            return f"Tool xatosi ({name}): {type(e).__name__}: {e}"

    # ==================== INTERNET ====================
    def web_search(self, query: str) -> str:
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=7))
            if not results:
                return "Hech narsa topilmadi."
            lines = []
            for i, r in enumerate(results, 1):
                lines.append(f"{i}. {r.get('title', '')}\n   {r.get('href', '')}\n   {r.get('body', '')[:280]}")
            return "\n\n".join(lines)
        except Exception as e:
            return f"Qidiruv xatosi: {e}"

    def browse_page(self, url: str) -> str:
        try:
            headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36"}
            r = requests.get(url, timeout=15, headers=headers)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")
            for tag in soup(["script", "style", "noscript", "iframe"]):
                tag.decompose()
            text = soup.get_text(separator="\n", strip=True)
            return text[:6000]
        except Exception as e:
            return f"Sahifani o‘qib bo‘lmadi: {e}"

    def http_get(self, url: str) -> str:
        try:
            r = requests.get(url, timeout=12, headers={"User-Agent": "Mozilla/5.0"})
            return f"Status: {r.status_code}\n\n{r.text[:4000]}"
        except Exception as e:
            return f"HTTP xatosi: {e}"

    # ==================== KOD ====================
    def run_python(self, code: str) -> str:
        try:
            safe_builtins = {
                "print": print, "len": len, "str": str, "int": int, "float": float,
                "list": list, "dict": dict, "set": set, "tuple": tuple,
                "range": range, "sum": sum, "min": min, "max": max, "abs": abs,
                "round": round, "sorted": sorted, "enumerate": enumerate,
                "zip": zip, "map": map, "filter": filter, "any": any, "all": all,
                "True": True, "False": False, "None": None, "bool": bool,
                "type": type, "isinstance": isinstance, "hasattr": hasattr,
            }
            local_vars = {}
            exec(code, {"__builtins__": safe_builtins}, local_vars)
            important = {k: v for k, v in local_vars.items() if not k.startswith("_")}
            if important:
                return "Natija:\n" + "\n".join(f"{k} = {repr(v)}" for k, v in important.items())
            return "Kod muvaffaqiyatli bajarildi."
        except Exception as e:
            return f"Python xatosi: {type(e).__name__}: {e}"

    def run_terminal(self, command: str) -> str:
        dangerous = [
            "rm -rf /", "rm -rf *", "mkfs", "dd if=", ":(){", "shutdown",
            "reboot", "> /dev/sd", "chmod -R 777 /", "mv /* ", "wget -O- | sh"
        ]
        cmd_lower = command.lower().strip()
        if any(d in cmd_lower for d in dangerous):
            return "Xavfli buyruq bloklandi!"
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True, timeout=60
            )
            output = (result.stdout + result.stderr).strip()
            return output[:5000] if output else "Buyruq bajarildi (chiqish yo‘q)."
        except subprocess.TimeoutExpired:
            return "Buyruq 60 soniyadan oshdi."
        except Exception as e:
            return f"Terminal xatosi: {e}"

    # ==================== FAYL ====================
    def read_file(self, path: str) -> str:
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            if len(content) > 10000:
                return content[:10000] + "\n\n... [fayl juda uzun, birinchi 10000 belgi ko‘rsatildi]"
            return content
        except Exception as e:
            return f"O‘qish xatosi: {e}"

    def write_file(self, path: str, content: str) -> str:
        try:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"Fayl yozildi: {path} ({len(content)} belgi)"
        except Exception as e:
            return f"Yozish xatosi: {e}"

    def append_file(self, path: str, content: str) -> str:
        try:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8") as f:
                f.write(content)
            return f"Fayl oxiriga qo‘shildi: {path}"
        except Exception as e:
            return f"Qo‘shish xatosi: {e}"

    def list_dir(self, path: str = ".") -> str:
        try:
            p = Path(path)
            if not p.exists():
                return f"Papka topilmadi: {path}"
            items = sorted(p.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
            if not items:
                return "Papka bo‘sh."
            lines = []
            for item in items:
                icon = "📁" if item.is_dir() else "📄"
                size = f" ({item.stat().st_size} bayt)" if item.is_file() else ""
                lines.append(f"{icon} {item.name}{size}")
            return "\n".join(lines)
        except Exception as e:
            return f"Xato: {e}"

    def make_dir(self, path: str) -> str:
        try:
            Path(path).mkdir(parents=True, exist_ok=True)
            return f"Papka yaratildi: {path}"
        except Exception as e:
            return f"Xato: {e}"

    def delete_file(self, path: str) -> str:
        try:
            p = Path(path)
            if not p.exists():
                return f"Fayl/papka topilmadi: {path}"
            if p.is_dir():
                return "Xavfsizlik uchun papkalarni o‘chirish o‘chirilgan. Faqat fayllarni o‘chirish mumkin."
            p.unlink()
            return f"Fayl o‘chirildi: {path}"
        except Exception as e:
            return f"O‘chirish xatosi: {e}"

    def file_exists(self, path: str) -> str:
        return "Ha, mavjud" if Path(path).exists() else "Yo‘q, mavjud emas"

    def get_file_info(self, path: str) -> str:
        try:
            p = Path(path)
            if not p.exists():
                return f"Topilmadi: {path}"
            stat = p.stat()
            return (
                f"Yo‘l: {p.resolve()}\n"
                f"Turi: {'Papka' if p.is_dir() else 'Fayl'}\n"
                f"Hajmi: {stat.st_size} bayt\n"
                f"O‘zgartirilgan: {datetime.fromtimestamp(stat.st_mtime)}"
            )
        except Exception as e:
            return f"Xato: {e}"

    # ==================== BILIM ====================
    def add_knowledge(self, fact: str) -> str:
        try:
            Path("knowledge").mkdir(exist_ok=True)
            with open("knowledge/base.md", "a", encoding="utf-8") as f:
                f.write(f"\n- {fact.strip()}\n")
            return "Bilim bazasiga qo‘shildi."
        except Exception as e:
            return f"Xato: {e}"

    def get_knowledge(self) -> str:
        try:
            with open("knowledge/base.md", "r", encoding="utf-8") as f:
                content = f.read()
            return content[:8000]
        except Exception as e:
            return f"O‘qib bo‘lmadi: {e}"

    def search_knowledge(self, query: str) -> str:
        try:
            with open("knowledge/base.md", "r", encoding="utf-8") as f:
                lines = f.readlines()
            query = query.lower()
            found = [line.strip() for line in lines if query in line.lower() and line.strip()]
            if not found:
                return "Bilim bazasidan hech narsa topilmadi."
            return "Topilganlar:\n" + "\n".join(f"• {f}" for f in found[:15])
        except Exception as e:
            return f"Xato: {e}"

    # ==================== YORDAMCHI ====================
    def get_time(self) -> str:
        now = datetime.now()
        return now.strftime("%Y-%m-%d %H:%M:%S") + f" | {now.strftime('%A')}"

    def calculator(self, expression: str) -> str:
        try:
            result = eval(expression, {"__builtins__": {}})
            return str(result)
        except Exception as e:
            return f"Hisoblash xatosi: {e}"

    def get_system_info(self) -> str:
        try:
            info = [
                f"Tizim: {platform.system()} {platform.release()}",
                f"Platforma: {platform.platform()}",
                f"Protsessor: {platform.processor() or 'Noma’lum'}",
                f"Python: {platform.python_version()}",
                f"Hostname: {socket.gethostname()}",
                f"Hozirgi papka: {os.getcwd()}",
            ]
            return "\n".join(info)
        except Exception as e:
            return f"Xato: {e}"

    def json_pretty(self, data: str) -> str:
        try:
            obj = json.loads(data)
            return json.dumps(obj, ensure_ascii=False, indent=2)
        except Exception as e:
            return f"JSON xatosi: {e}"

    def download_file(self, url: str, path: str) -> str:
        try:
            r = requests.get(url, timeout=30, stream=True)
            r.raise_for_status()
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            with open(path, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
            size = Path(path).stat().st_size
            return f"Yuklab olindi: {path} ({size} bayt)"
        except Exception as e:
            return f"Yuklash xatosi: {e}"
