# Tayyor retseptlar

Agent loyiha yasaganda shu tartibda ishlaydi:

1. Nima kerakligini bir gapda ayting.
2. `scaffold_project` bilan skelet yarating (todo, calculator, flask, script).
3. `read_file` bilan main.py ni o'qing.
4. Kerak bo'lsa `write_file` bilan to'ldiring.
5. `run_python` yoki `run_terminal` bilan tekshiring.
6. Foydalanuvchiga qayerda turganini va qanday ishga tushirishni yozing.

## Todo

kind: todo. Buyruqlar: add, list, done, quit. Ma'lumot todos.json da.

## Kalkulyator

kind: calculator. Faqat oddiy ifoda. Fayl va tarmoq yo'q.

## Flask

kind: flask. Avval `pip install flask`. Keyin `python main.py`. Brauzer: http://127.0.0.1:5000

## Termux

```bash
pkg update
pkg install python git
pip install -r requirements.txt
ollama serve
```

Ollama Termuxda og'ir bo'lishi mumkin. Model 3B dan katta bo'lmasin.

## Xato tuzatish

1. Xato matnini o'qing.
2. Faylni read_file qiling.
3. Kichik o'zgarish yozing.
4. Qayta ishga tushiring.
5. Ishlamasa web_search qiling.
