import json, os
FILE = "todos.json"

def load():
    if not os.path.exists(FILE):
        return []
    with open(FILE, encoding="utf-8") as f:
        return json.load(f)

def save(items):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

def main():
    items = load()
    while True:
        cmd = input("add/list/done/quit> ").strip()
        if cmd == "quit":
            break
        if cmd == "list":
            for i, it in enumerate(items):
                mark = "x" if it["done"] else " "
                print(f"[{mark}] {i} {it['text']}")
        elif cmd.startswith("add "):
            items.append({"text": cmd[4:], "done": False})
            save(items)
        elif cmd.startswith("done "):
            items[int(cmd[5:])]["done"] = True
            save(items)

if __name__ == "__main__":
    main()
