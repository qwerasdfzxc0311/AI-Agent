# Universal AI Agent v4

To'liq **local** (faqat Ollama), mustaqil ishlaydigan agent.

U nima qila oladi:
- so'rovni tushunib, qadamlarga bo'ladi
- Python kod yozadi va ishga tushiradi
- fayl va papka yaratadi
- tayyor loyiha skeleti yasaydi (`scaffold_project`)
- internetdan qidiradi va sahifa o'qiydi
- xotira va bilim bazasidan foydalanadi
- xavfli terminal buyruqlarini bloklaydi

## Ishga tushirish

```bash
ollama serve
ollama pull llama3.2

git clone https://github.com/qwerasdfzxc0311/AI-Agent.git
cd AI-Agent
pip install -r requirements.txt
python main.py
```

Modelni `.env` da almashtirish mumkin:

```
OLLAMA_MODEL=llama3.2
```

Tavsiya: kichik telefon/Termux uchun `llama3.2` yoki `phi3`. Murakkab kod uchun `qwen2.5` yoki `llama3.1`.

## Chat buyruqlari

- `/help` yordam
- `/tools` tool ro'yxati
- `/knowledge` bilim bazasining boshi
- `exit` chiqish

## Misollar

- Menga todo dasturi yasab ber
- Kalkulyator yozib, main.py ga saqla
- knowledge/recipes.md ni o'qib, shu shablon asosida loyiha qil
- Bu xatoni tuzat

Versiya: 4.0
