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
            "list_dir": self.list_dir,
            "get_time": self.get_time,
            "calculator": self.calculator,
            "add_knowledge": self.add_knowledge,
        }

    def get_tools_description(self) -> str:
        desc = {
            "web_search": "Internetdan qidirish. Input: {\"query\": \"so‘rov\"}",
            "browse_page": "Sahifani o‘qish. Input: {\"url\": \"https://...\"}",
            "run_python": "Python kodini bajarish. Input: {\"code\": \"print(1+1)\"}",
            "run_terminal": "Terminal buyrug‘i (xavfsiz). Input: {\"command\": \"ls\"}",
            "read_file": "Fayl o‘qish. Input: {\"path\": \"file.txt\"}",
            "write_file": "Fayl yozish. Input: {\"path\": \"file.txt\", \"content\": \"...\"}",
            "list_dir": "Papkani ko‘rish. Input: {\"path\": \".\"}",
            "get_time": "Hozirgi vaqt. Input: {}",
            "calculator": "Hisoblash. Input: {\"expression\": \"2+2*3\"}",
            "add_knowledge": "Bilim bazasiga qo‘shish. Input: {\"fact\": \"...\"}",
        }
        return "\n".join(f"- {k}: {v}" for k, v in desc.items())

    def execute(self, name: str, params: dict) -> str:
        if name not in self.tools:
            return f"Xato: '{name}' tool topilmadi"
        try:
            return self.tools[name](**params)
        except Exception as e:
            return f"Tool xatosi: {str(e)}"

    def web_search(self, query: str) -> str:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        if not results:
            return "Hech narsa topilmadi"
        return "\n\n".join(f"{r['title']}\n{r['href']}\n{r['body']}" for r in results)

    def browse_page(self, url: str) -> str:
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(r.text, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        return text[:4000]

    def run_python(self, code: str) -> str:
        try:
            local = {}
            exec(code, {"__builtins__": __builtins__}, local)
            return str(local) if local else "Kod muvaffaqiyatli bajarildi"
        except Exception as e:
            return f"Python xatosi: {e}"

    def run_terminal(self, command: str) -> str:
        # Xavfsizlik: xavfli buyruqlarni bloklash
        dangerous = ["rm -rf", "mkfs", "dd if=", ":(){", "shutdown", "reboot"]
        if any(d in command for d in dangerous):
            return "Xavfli buyruq bloklandi!"
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            return (result.stdout + result.stderr)[:3000] or "Buyruq bajarildi"
        except Exception as e:
            return str(e)

    def read_file(self, path: str) -> str:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()[:5000]

    def write_file(self, path: str, content: str) -> str:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Fayl yozildi: {path}"

    def list_dir(self, path: str = ".") -> str:
        items = os.listdir(path)
        return "\n".join(items)

    def get_time(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def calculator(self, expression: str) -> str:
        try:
            return str(eval(expression, {"__builtins__": {}}))
        except Exception as e:
            return f"Hisoblash xatosi: {e}"

    def add_knowledge(self, fact: str) -> str:
        os.makedirs("knowledge", exist_ok=True)
        with open("knowledge/base.md", "a", encoding="utf-8") as f:
            f.write(f"\n- {fact}\n")
        return "Bilim bazasiga qo‘shildi"
