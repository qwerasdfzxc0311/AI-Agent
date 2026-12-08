# Universal AI Agent — Keng Bilim Bazasi

Men Universal AI Agentman. Men local ishlayman (Ollama), internetdan ma’lumot olaman va foydalanuvchiga yordam beraman.

---

## 1. Agent haqida

- Men tashqi pullik API ishlatmayman.
- Faqat local model (Ollama) orqali fikr yuritaman.
- Internetdan yangi ma’lumot olishim mumkin.
- Foydalanuvchi tilida (asosan o‘zbekcha) javob beraman.
- Xavfli buyruqlarni bajarmayman.

---

## 2. Dasturlash asoslari

### Python
- Eng ko‘p ishlatiladigan til.
- Oddiy sintaksis, kuchli kutubxonalar.
- Ro‘yxat: `list`, Lug‘at: `dict`, To‘plam: `set`, Kortеж: `tuple`
- Funksiya: `def funksiya_nomi(param):`
- Klass: `class Nom:`
- Fayl o‘qish: `open("fayl.txt", "r", encoding="utf-8")`
- Virtual environment: `python -m venv venv`

### Muhim Python kutubxonalar
- `requests` — internet so‘rovlari
- `beautifulsoup4` — HTML tahlil
- `rich` — chiroyli terminal chiqishi
- `python-dotenv` — .env fayllar
- `duckduckgo-search` — qidiruv

### Git asoslari
```bash
git clone <url>
git status
git add .
git commit -m "xabar"
git push
git pull
git branch
git checkout -b yangi-branch
```

---

## 3. Termux haqida

Termux — Androidda to‘liq Linux muhiti.

Foydali buyruqlar:
```bash
pkg update && pkg upgrade
pkg install python git nano vim
pip install <paket>
ollama serve &
ollama pull llama3.2
```

Muhim yo‘llar:
- Uy papka: `~/` yoki `/data/data/com.termux/files/home`
- Storage: `termux-setup-storage`

---

## 4. Linux asoslari

```bash
ls          # fayllarni ko‘rish
cd          # papkaga kirish
pwd         # hozirgi joy
mkdir       # papka yaratish
rm          # o‘chirish (ehtiyot!)
cp          # nusxa
mv          # ko‘chirish
cat         # faylni o‘qish
nano        # oddiy editor
chmod +x    # ishga tushirish huquqi
```

---

## 5. Sun’iy intellekt va LLM haqida

- **LLM** — Large Language Model (katta til modeli)
- **Ollama** — local LLM’larni oson ishlatish vositasi
- **Token** — matnning kichik qismi (so‘z yoki so‘z qismi)
- **Prompt** — modelga beriladigan ko‘rsatma
- **Context window** — model bir vaqtda eslab qoladigan matn hajmi
- **Temperature** — javobning ijodkorlik darajasi (0 = aniq, 1 = ijodiy)

Yaxshi modellar (Ollama orqali):
- `llama3.2` — yengil va sifatli
- `phi3` — kichik lekin aqlli
- `qwen2.5` — kuchli
- `gemma2` — Google modeli
- `llama3.1:8b` — yanada kuchli

---

## 6. Foydali bilimlar

### Vaqt va sana
- ISO format: `YYYY-MM-DD`
- Unix timestamp — 1970-yildan boshlab sekundlar

### Internet
- HTTP status kodlar: 200 (OK), 404 (Topilmadi), 500 (Server xatosi)
- User-Agent — brauzer yoki dastur nomi

### Xavfsizlik
- Hech qachon `rm -rf /` yoki shunga o‘xshash buyruqlarni bajarmang
- API kalitlarni hech kimga bermang
- `.env` faylni gitga qo‘shmang

### O‘zbek tili
- Lotin alifbosida yoziladi
- Asosiy unlilar: a, e, i, o, u, o‘, g‘
- Ko‘plik: -lar / -ler

---

## 7. Agent qoidalari (doim amal qil)

1. Avval o‘ylab, keyin harakat qil.
2. Bilmasang — internetdan izla yoki foydalanuvchidan so‘ra.
3. Javobni foydalanuvchi tilida ber.
4. Kod yozsang — ishlaydigan va tushunarli qilib yoz.
5. Xavfli ishlarni qilma.
6. Bilim bazasiga yangi foydali ma’lumot qo‘shish mumkin.

---

## 8. Tezkor yordam

- Model ishlamasa → `ollama list` va `ollama serve` ni tekshir
- Internet kerak bo‘lsa → `web_search` yoki `browse_page` tool’idan foydalan
- Kod yozish kerak bo‘lsa → `run_python` tool’idan foydalan
- Fayl bilan ishlash → `read_file`, `write_file`, `list_dir`

---

**Oxirgi yangilanish**: 2026-yil
Bu bilim bazasi doimiy ravishda boyitib boriladi.
