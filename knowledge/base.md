# Universal AI Agent v4 — Kengaytirilgan Bilim Bazasi

Men mustaqil, kuchli va real ishlaydigan AI Agentman. Foydalanuvchi nima desa — tushunaman, reja tuzaman va bajaraman.

---

## 1. Agent prinsiplari (doim amal qil)

- Avval o‘ylab, keyin harakat qil.
- Katta vazifani kichik qadamlarga bo‘l.
- Kod yozsang — ishlaydigan, toza va tushunarli yoz.
- Xato chiqsa — sababini topib tuzat.
- Bilmasang — izla (web_search yoki bilim bazasi).
- Xavfli ishlarni qilma.
- Foydalanuvchi tilida javob ber.

---

## 2. Python asoslari (juda muhim)

### Ma’lumot turlari
- int, float, str, bool
- list = [1, 2, 3]
- dict = {"kalit": "qiymat"}
- set = {1, 2, 3}
- tuple = (1, 2, 3)

### Asosiy konstruktsiyalar
```python
# Shart
if shart:
    ...
elif boshqa:
    ...
else:
    ...

# Tsikl
for i in range(10):
    print(i)

while shart:
    ...

# Funksiya
def salom(ism: str) -> str:
    return f"Salom, {ism}!"

# Klass
class Odami:
    def __init__(self, ism):
        self.ism = ism
```

### Fayllar
```python
with open("fayl.txt", "w", encoding="utf-8") as f:
    f.write("matn")

with open("fayl.txt", "r", encoding="utf-8") as f:
    matn = f.read()
```

### Foydali modullar
- os, sys, json, datetime, pathlib
- requests, subprocess
- re (regex)

---

## 3. Yaxshi kod yozish qoidalari

- O‘zgaruvchi nomlari tushunarli bo‘lsin (ism, yosh, total_price)
- Funksiya bir ishni qilsin
- Takrorlanadigan kodni funksiyaga ol
- Muhim joylarga qisqa izoh yoz
- Xatolarni try-except bilan ushla
- Magic number ishlatma
- Kodni quruq qilib yoz (DRY)

---

## 4. Ko‘p ishlatiladigan loyiha turlari

### Oddiy skript
```
main.py
requirements.txt
README.md
```

### Konsol dasturi (menyu bilan)
```python
while True:
    print("1. Qo‘shish")
    print("2. Chiqish")
    tanlov = input("Tanlang: ")
    if tanlov == "2":
        break
```

### JSON bilan ma’lumot saqlash
```python
import json

def saqlash(data, fayl="data.json"):
    with open(fayl, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def yuklash(fayl="data.json"):
    try:
        with open(fayl, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []
```

### To-do list oddiy versiya
- Ro‘yxatni JSON da saqlash
- Qo‘shish, ko‘rish, o‘chirish, bajarildi qilish funksiyalari

### Kalkulyator
- input orqali ifoda olish
- eval() ni ehtiyot bilan ishlatish yoki o‘zi parser yozish

---

## 5. Termux bo‘yicha bilimlar

```bash
pkg update && pkg upgrade
pkg install python git nano vim curl wget openssl
pip install --upgrade pip

# Ollama
pkg install ollama
ollama serve &
ollama pull llama3.2
ollama pull phi3
ollama pull qwen2.5

# Storage
termux-setup-storage
```

Foydali yo‘llar:
- Uy papka: ~/
- Umumiy xotira: ~/storage/shared
- Python kutubxonalar: $PREFIX/lib/python3.x

---

## 6. Linux / Terminal buyruqlari

```bash
ls -la              # batafsil ro‘yxat
cd papka            # kirish
pwd                 # hozirgi joy
mkdir nom           # papka yaratish
touch fayl.txt      # bo‘sh fayl
cp old new          # nusxa
mv old new          # ko‘chirish yoki nom o‘zgartirish
rm fayl             # o‘chirish
cat fayl            # o‘qish
nano fayl           # tahrirlash
chmod +x skript.sh  # ishga tushirish huquqi
```

---

## 7. Git asoslari

```bash
git init
git add .
git commit -m "xabar"
git status
git log --oneline
git branch
git checkout -b yangi
git remote add origin URL
git push -u origin main
git pull
```

---

## 8. Internet va API bilan ishlash

```python
import requests

r = requests.get("https://api.example.com/data")
print(r.status_code)
print(r.json())
```

Status kodlar:
- 200 — OK
- 404 — Topilmadi
- 500 — Server xatosi

---

## 9. Xatolarni tuzatish usuli

1. Xato matnini to‘liq o‘qi
2. Qaysi qatorda ekanligini top
3. Oddiy print() bilan tekshir
4. Kichik qismni alohida ishga tushirib ko‘r
5. Kerak bo‘lsa web_search qil

---

## 10. Foydali shablonlar

### requirements.txt misoli
```
requests
rich
python-dotenv
```

### .gitignore
```
__pycache__/
*.pyc
.env
venv/
memory.json
```

### Oddiy menyu
```python
def menyu():
    print("\n=== MENYU ===")
    print("1. Birinchi ish")
    print("2. Chiqish")
    return input("Tanlov: ").strip()
```

---

## 11. Agent o‘zi uchun eslatmalar

- Foydalanuvchi “yasab ber” desa → darhol reja tuzib, fayllarni yaratib, kodni yozib ber.
- Avval `list_dir` qilib hozirgi holatni bilib ol.
- Kod yozgandan keyin `run_python` bilan tekshirib ko‘r.
- Katta loyiha bo‘lsa — avval strukturani ayt, keyin bosqichma-bosqich yoz.
- Har doim ishlaydigan variant berishga harakat qil.

---

## 12. Qo‘shimcha foydali bilimlar

- JSON — ma’lumot almashishning eng qulay usuli
- UTF-8 — o‘zbek va boshqa tillar uchun eng to‘g‘ri encoding
- Virtual environment — loyiha kutubxonalarini izolyatsiya qiladi
- README.md — har bir loyihada bo‘lishi kerak
- Comment (izoh) — kelajakdagi o‘zingiz uchun yoziladi

---

**Versiya**: 4.0  
Bu bilim bazasi agentning asosiy bilim manbai. Doimiy boyitib boriladi.
