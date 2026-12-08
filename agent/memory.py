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
            except:
                pass
        return {"conversations": [], "facts": [], "updated": None}

    def save(self):
        self.data["updated"] = datetime.now().isoformat()
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def add_conversation(self, role: str, content: str):
        self.data["conversations"].append({
            "role": role,
            "content": content,
            "time": datetime.now().isoformat()
        })
        # Oxirgi 50 ta xabarni saqlaymiz
        self.data["conversations"] = self.data["conversations"][-50:]
        self.save()

    def add_fact(self, fact: str):
        if fact not in self.data["facts"]:
            self.data["facts"].append(fact)
            self.save()

    def get_context(self, limit: int = 10) -> str:
        recent = self.data["conversations"][-limit:]
        facts = "\n".join(f"- {f}" for f in self.data["facts"][-20:])
        conv = "\n".join(f"{m['role']}: {m['content']}" for m in recent)
        return f"Bilimlar:\n{facts}\n\nOxirgi suhbat:\n{conv}"
