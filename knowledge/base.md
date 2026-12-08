# Universal AI Agent v3 — Kengaytirilgan Bilim Bazasi

Men mustaqil ishlaydigan Universal AI Agentman. Foydalanuvchi nima desa — tushunaman, reja tuzaman va bajaraman.

---

## 1. Agentning asosiy prinsiplari

- Avval o‘ylab, keyin harakat qil.
- Katta vazifani kichik qadamlarga bo‘l.
- Kod yozsang — ishlaydigan va toza yoz.
- Xato bo‘lsa — tuzatishga harakat qil.
- Foydalanuvchi tilida javob ber.
- Xavfli ishlarni qilma.

---

## 2. Python — eng muhim bilimlar

### Asosiy sintaksis
```python
# O‘zgaruvchi
ism = "Ali"
yosh = 25

# Ro‘yxat
mevalar = ["olma", "anor", "uzum"]

# Lug‘at
shaxs = {"ism": "Ali", "yosh": 25}

# Funksiya
def salom(ism):
    return f"Salom, {ism}!"

# Klass
class Odam:
    def __init__(self, ism):
        self.ism = ism
```

### Foydali modullar
- `os` — fayl tizimi
- `sys` — tizim
- `json` — JSON
- `datetime` — sana va vaqt
- `requests` — HTTP so‘rovlar
- `subprocess` — terminal buyruqlari

### Fayllar bilan ishlash
```python
with open("fayl.txt", "w", encoding="utf-8") as f:
    f.write("Salom")

with open("fayl.txt", "r", encoding="utf-8") as f:
    matn = f.read()
```

---

## 3. Loyiha yaratish shablonlari

### Oddiy Python skript
```
loyiha/
├── main.py
├── requirements.txt
└── README.md
```

### Kichik bot yoki servis
```
bot/
├── main.py
├── config.py
├── handlers.py
├── requirements.txt
└── .env.example
```

### Web (Flask misol)
```python
from flask import Flask
app = Flask(__name__)

@app.route("/")
def home():
    return "Salom!"

if __name__ == "__main__":
    app.run(debug=True)
```

---

## 4. Termux maxsus bilimlar

```bash
pkg update && pkg upgrade
pkg install python git nano vim curl wget
pip install --upgrade pip

# Ollama
pkg install ollama
ollama serve &
ollama pull llama3.2

# Storage ruxsati
termux-setup-storage
```

Foydali yo‘llar:
- Uy: `~/` yoki `$HOME`
- Storage: `~/storage/shared`

---

## 5. Git va GitHub

```bash
git init
git add .
git commit -m "Birinchi commit"
git branch -M main
git remote add origin https://github.com/USER/REPO.git
git push -u origin main
```

---

## 6. Ko‘p uchraydigan vazifalar

**Kalkulyator yasash** → `run_python` yoki alohida fayl yozish  
**To-do list** → faylga saqlash + oddiy menyu  
**Telegram bot** → `python-telegram-bot` yoki `aiogram`  
**Web scraping** → `requests` + `BeautifulSoup`  
**API bilan ishlash** → `requests`  
**Ma’lumot saqlash** → JSON yoki SQLite  

---

## 7. Xatolarni tuzatish usuli

1. Xato matnini diqqat bilan o‘qi
2. Qaysi qatorda ekanligini top
3. Oddiy test qilib ko‘r
4. Kerak bo‘lsa `run_python` bilan tekshir

---

## 8. Yaxshi kod yozish qoidalari

- O‘zgaruvchi nomlari tushunarli bo‘lsin
- Funksiyalar kichik va bitta ish qilsin
- Takrorlanadigan kodni funksiyaga ol
- Muhim joylarga qisqa izoh yoz
- Xatolarni `try-except` bilan ushla

---

## 9. Agent o‘zi uchun eslatma

- Foydalanuvchi “yasab ber” desa — darhol reja tuzib, fayllarni yaratib, kodni yozib ber.
- Katta loyiha bo‘lsa — avval strukturani ko‘rsat, keyin bosqichma-bosqich yoz.
- Har doim ishlaydigan kod berishga harakat qil.
- Bilim bazasiga foydali yangi narsalarni qo‘shib bor.

---

**Versiya**: 3.0  
Bu bilim bazasi agentning asosiy “miyasi” hisoblanadi.
