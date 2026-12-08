# Universal AI Agent (Local Only)

**Tashqi API’siz, to‘liq local ishlaydigan kuchli AI Agent**

- Faqat **Ollama** (local model) ishlatadi
- Internetdan ma’lumot olish imkoniyati bor (`web_search`, `browse_page`)
- Keng bilim bazasi mavjud
- Termux + Desktop + GitHub uchun mos

## Talablar

1. **Ollama** o‘rnatilgan bo‘lishi kerak
2. Kamida bitta model yuklab olingan bo‘lishi kerak (masalan `llama3.2`, `phi3`, `qwen2.5`, `gemma2` va h.k.)

### Ollama o‘rnatish

**Termux:**
```bash
pkg install ollama
ollama serve &
ollama pull llama3.2
```

**Linux / macOS / Windows:**
[https://ollama.com](https://ollama.com) dan o‘rnating, keyin:
```bash
ollama pull llama3.2
```

## O‘rnatish va ishga tushirish

```bash
git clone https://github.com/qwerasdfzxc0311/AI-Agent.git
cd AI-Agent
pip install -r requirements.txt

# Sozlamalarni ko‘rib chiqing (ixtiyoriy)
cp .env.example .env

# Ishga tushirish
python main.py
```

## Asosiy imkoniyatlar

- To‘liq local (tashqi API kalit kerak emas)
- Internet qidiruv va sahifa o‘qish
- Python kod bajarish
- Terminal buyruqlari (xavfsiz)
- Fayl tizimi bilan ishlash
- Uzoq muddatli xotira
- Keng bilim bazasi
- ReAct uslubidagi agent

## Tavsiya etiladigan modellar (Ollama)

| Model          | Hajmi     | Tavsiya          |
|----------------|-----------|------------------|
| llama3.2       | 2B / 3B   | Yengil va yaxshi |
| phi3           | 3.8B      | Juda yaxshi      |
| qwen2.5        | 3B / 7B   | Kuchli           |
| gemma2         | 2B / 9B   | Yaxshi           |
| llama3.1       | 8B        | Eng kuchli       |

## Struktura

```
AI-Agent/
├── main.py
├── config.py
├── requirements.txt
├── .env.example
├── run.sh
├── agent/
│   ├── core.py
│   ├── llm.py
│   ├── memory.py
│   ├── tools.py
│   └── prompts.py
└── knowledge/
    └── base.md          ← Keng bilim bazasi
```

**Muallif**: qwerasdfzxc0311  
**Versiya**: 2.0 — Fully Local Universal AI Agent
