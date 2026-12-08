import sys
from finance_app.service import FinanceService

def main(argv):
    svc = FinanceService()
    if len(argv) < 2:
        print("buyruq: add-account | add-tx | accounts | txs | report")
        return 0
    cmd = argv[1]
    if cmd == "add-account":
        if len(argv) < 3:
            print("add-account NAME")
            return 1
        print(svc.add_account(argv[2]))
    elif cmd == "add-tx":
        if len(argv) < 5:
            print("add-tx ACCOUNT AMOUNT CATEGORY NOTE")
            return 1
        note = " ".join(argv[5:])
        print(svc.add_tx(argv[2], argv[3], argv[4], note))
    elif cmd == "accounts":
        print(svc.accounts_text())
    elif cmd == "txs":
        print(svc.txs_text())
    elif cmd == "report":
        print(svc.report_text())
    else:
        print("noma'lum buyruq")
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
