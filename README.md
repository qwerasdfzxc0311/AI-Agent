# Universal AI Agent

**Kuchli, universal, Termux + GitHub + Desktop uchun mos AI Agent**

Bu agent o‘zi o‘rganadi, xotiraga ega, ko‘p tool’lardan foydalanadi va turli LLM’lar bilan ishlaydi (OpenAI, Groq, Ollama, xAI/Grok, Anthropic va boshqalar).

## Asosiy imkoniyatlar

- Multi-LLM support (OpenAI, Groq, Ollama, xAI, Anthropic)
- ReAct-style agent loop
- Uzoq muddatli xotira (JSON)
- Tool calling: web search, code execution, file system, terminal, datetime, calculator, knowledge
- Termux uchun optimallashtirilgan
- Self-reflection va bilim bazasi
- Oson sozlash (.env orqali)

## O‘rnatish

### 1. Repositoryni klonlash
```bash
git clone https://github.com/qwerasdfzxc0311/AI-Agent.git
cd AI-Agent
```

### 2. Virtual environment (tavsiya etiladi)
```bash
python -m venv venv
source venv/bin/activate   # Termux / Linux / macOS
```

### 3. Kutubxonalarni o‘rnatish
```bash
pip install -r requirements.txt
```

### 4. API kalitlarini sozlash
```bash
cp .env.example .env
nano .env
```

`.env` fayliga kamida bitta LLM kalitini yozing (Groq tavsiya etiladi — tez va bepul).

### 5. Ishga tushirish
```bash
python main.py
```

Yoki:
```bash
bash run.sh
```

## Termux uchun maxsus

```bash
pkg update && pkg upgrade
pkg install python git
pip install -r requirements.txt
python main.py
```

## Foydalanish

Agent ishga tushgandan keyin oddiy til bilan gaplashing:
- "Bugun ob-havo qanday?"
- "Python da fibonacci funksiyasini yoz"
- "Bu mavzu bo‘yicha bilim bazangga qo‘sh"
- "Hozirgi vaqtni ayt"

## Struktura

```
AI-Agent/
├── main.py              # Asosiy kirish nuqtasi
├── config.py            # Sozlamalar
├── requirements.txt
├── .env.example
├── run.sh
├── agent/
│   ├── __init__.py
│   ├── core.py          # Agent mantiqi (ReAct loop)
│   ├── llm.py           # Multi-provider LLM
│   ├── memory.py        # Xotira tizimi
│   ├── tools.py         # Barcha tool’lar
│   └── prompts.py       # System promptlar
└── knowledge/
    └── base.md          # Boshlang‘ich bilim bazasi
```

## Rivojlantirish

- Yangi tool qo‘shish → `agent/tools.py`
- Bilim bazasini to‘ldirish → `knowledge/base.md`
- System promptni o‘zgartirish → `agent/prompts.py`

---
**Muallif**: qwerasdfzxc0311  
**Versiya**: 1.0 — Universal AI Agent
