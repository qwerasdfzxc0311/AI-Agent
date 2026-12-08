import json
import os
from datetime import datetime
import config

class Memory:
    def __init__(self, filepath: str = None):
        self.filepath = filepath or config.MEMORY_FILE
        self.data = self._load()

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"conversations": [], "facts": [], "updated": None}

    def save(self):
        self.data["updated"] = datetime.now().isoformat()
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def add_conversation(self, role: str, content: str):
        text = content if len(content) <= 2000 else content[:2000] + "..."
        self.data["conversations"].append({
            "role": role,
            "content": text,
            "time": datetime.now().isoformat(),
        })
        self.data["conversations"] = self.data["conversations"][-80:]
        self.save()

    def add_fact(self, fact: str):
        fact = fact.strip()
        if fact and fact not in self.data["facts"]:
            self.data["facts"].append(fact)
            self.data["facts"] = self.data["facts"][-40:]
            self.save()

    def get_context(self, limit: int = 10) -> str:
        recent = self.data["conversations"][-limit:]
        facts = "\n".join("- " + f for f in self.data["facts"][-12:])
        conv = "\n".join(m["role"] + ": " + m["content"][:500] for m in recent)
        return "Faktlar:\n" + facts + "\n\nSuhbat:\n" + conv
