# Universal AI Agent v6

Local Ollama agent. Oddiy skript ham, bir necha faylli prototip ham yasaydi.

## Ishga tushirish

```bash
ollama serve
ollama pull llama3.2
git clone https://github.com/qwerasdfzxc0311/AI-Agent.git
cd AI-Agent
pip install -r requirements.txt
python main.py
```

## Katta loyiha

Agentga shunday yozing: "menga shaxsiy moliya dasturining prototipini yasab ber".

U `projects/<nom>/` ichida SQLite ilova yaratadi:

```bash
python main.py add-account Naqd
python main.py add-tx Naqd -15000 oziq non
python main.py report
```

Bu bank ilovasi emas. Pul o'tkazmaydi. Lokal daftar.

Boshqa turlari: todo, notes, calculator, flask, script.

Katta faylni `read_file` start/end bilan o'qiydi. Tuzatish `edit_file`. Tekshiruv `py_compile` va `run_file`.

Versiya: 6.0
