# Universal AI Agent v5

Local Ollama agent. Kod yozadi, tahrirlaydi, tekshiradi. Pullik API yo'q.

## Ishga tushirish

```bash
ollama serve
ollama pull llama3.2
git clone https://github.com/qwerasdfzxc0311/AI-Agent.git
cd AI-Agent
pip install -r requirements.txt
python main.py
```

`.env` ixtiyoriy:

```
OLLAMA_MODEL=llama3.2
MAX_STEPS=20
```

## Yangi imkoniyatlar

- `edit_file` — faylning faqat kerakli joyini almashtirish
- `run_file` — py faylni ishga tushirish
- `notes` loyiha turi
- `git_status`, `git_diff`, `git_commit` (`.env` va `memory.json` rad etiladi)
- Bilim: `knowledge/base.md`, `recipes.md`, `patterns.md`, `learned.md`

Input so'raydigan dasturni agent avtomatik ishga tushirmaydi. U terminalda ochiq qoladi.

Versiya: 5.0
