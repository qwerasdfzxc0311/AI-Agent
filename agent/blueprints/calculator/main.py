def main():
    print("Chiqish: q")
    while True:
        expr = input("> ").strip()
        if expr in ("q", "quit"):
            break
        try:
            print(eval(expr, {"__builtins__": {}}, {}))
        except Exception as e:
            print("Xato:", e)

if __name__ == "__main__":
    main()
