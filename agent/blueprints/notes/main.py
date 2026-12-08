import json, os
FILE = "notes.json"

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
        cmd = input("add/list/find/quit> ").strip()
        if cmd == "quit":
            break
        if cmd == "list":
            for i, it in enumerate(items):
                print(i, it["title"])
        elif cmd.startswith("add "):
            title, _, body = cmd[4:].partition("|")
            items.append({"title": title.strip(), "body": body.strip()})
            save(items)
        elif cmd.startswith("find "):
            q = cmd[5:].lower()
            for it in items:
                if q in it["title"].lower() or q in it["body"].lower():
                    print(it["title"], "-", it["body"])

if __name__ == "__main__":
    main()
