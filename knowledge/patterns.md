# Naqshlar

## JSON fayl
import json, os
def load(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

## Xatoni ushlash
try:
    n = int(text)
except ValueError:
    print("Son kiriting")

## Papka bo'yicha fayllar
for name in os.listdir(path):
    full = os.path.join(path, name)
    if os.path.isfile(full):
        print(name, os.path.getsize(full))

## Tuzatish tartibi
1. Xato matnini o'qi.
2. read_file.
3. edit_file, old aniq va yagona bo'lsin.
4. python -m py_compile path

## Termux
pkg update
pkg install python git
pip install -r requirements.txt
Kichik model: llama3.2 yoki phi3. 7B dan kattasi telefonni to'ldirishi mumkin.

## Ollama
ollama serve
ollama list
Model nomi .env dagi OLLAMA_MODEL bilan bir xil bo'lsin.
