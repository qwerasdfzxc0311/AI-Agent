# Universal AI Agent v4

**To‘liq local • Mustaqil • Ko‘p tool’li • Boy bilim bazali AI Agent**

Bu agent Ollama orqali local ishlaydi, internetdan ma’lumot oladi, kod yozadi, fayllar yaratadi va real vazifalarni bajaradi.

## Asosiy imkoniyatlar

- 20+ tool (fayl, terminal, python, internet, bilim bazasi va h.k.)
- Keng bilim bazasi
- Mustaqil reja tuzish va bajarish
- Termux + Desktop uchun mos
- Tashqi pullik API’siz

## O‘rnatish

```bash
# 1. Ollama
pkg install ollama          # Termux
ollama serve &
ollama pull llama3.2

# 2. Agent
git clone https://github.com/qwerasdfzxc0311/AI-Agent.git
cd AI-Agent
pip install -r requirements.txt
python main.py
```

## Misol so‘rovlar

- Menga oddiy to-do list dasturi yasab ber
- Termux uchun kalkulyator yoz
- Bu xatoni tuzat
- Yangi loyiha strukturasini yarat
- Bilim bazangga yangi narsa qo‘sh

## Struktura

```
AI-Agent/
├── main.py
├── config.py
├── requirements.txt
├── agent/
│   ├── core.py
│   ├── llm.py
│   ├── memory.py
│   ├── tools.py      ← ko‘p tool’lar shu yerda
│   └── prompts.py
└── knowledge/
    └── base.md       ← katta bilim bazasi
```

**Versiya**: 4.0
