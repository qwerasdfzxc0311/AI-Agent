import json
import os
import re

import config
from .llm import LLM
from .memory import Memory
from .prompts import SYSTEM_PROMPT
from .tools import ToolRegistry


class UniversalAgent:
    def __init__(self):
        self.llm = LLM()
        self.memory = Memory()
        self.tools = ToolRegistry(self.memory)
        self.max_steps = config.MAX_STEPS

    def _knowledge_excerpt(self) -> str:
        parts = []
        for name in ("base.md", "recipes.md", "patterns.md", "large_projects.md"):
            path = os.path.join(config.KNOWLEDGE_DIR, name)
            if not os.path.exists(path):
                continue
            with open(path, "r", encoding="utf-8") as f:
                parts.append(f.read()[:900])
        return "\n\n".join(parts)[:2200] if parts else "(bilim bazasi topilmadi)"

    def _extract_json_object(self, text: str):
        start = text.find("{")
        if start < 0:
            return None
        depth = 0
        in_str = False
        esc = False
        for i, ch in enumerate(text[start:], start):
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    raw = text[start : i + 1]
                    try:
                        value = json.loads(raw)
                    except json.JSONDecodeError:
                        return None
                    return value if isinstance(value, dict) else None
        return None

    def run(self, user_input: str) -> str:
        self.memory.add_conversation("user", user_input)
        system = SYSTEM_PROMPT.format(
            tools_description=self.tools.get_tools_description(),
            knowledge_excerpt=self._knowledge_excerpt(),
        )
        messages = [
            {"role": "system", "content": system},
            {
                "role": "user",
                "content": "Oldingi suhbat:\n" + self.memory.get_context(limit=6) + "\n\nSo'rov: " + user_input,
            },
        ]

        for step in range(1, self.max_steps + 1):
            response = self.llm.chat(messages)
            if not response:
                return "Model bo'sh javob qaytardi"
            if response.startswith("[Xato]"):
                return response
            messages.append({"role": "assistant", "content": response})

            if "Final Answer:" in response:
                answer = response.split("Final Answer:", 1)[-1].strip()
                self.memory.add_conversation("assistant", answer)
                return answer

            action = re.search(r"Action:\s*([A-Za-z0-9_]+)", response)
            if not action:
                text = response.strip()
                self.memory.add_conversation("assistant", text)
                return text

            tool_name = action.group(1)
            after = response.split("Action Input:", 1)
            params = self._extract_json_object(after[1]) if len(after) > 1 else None
            if params is None:
                messages.append({
                    "role": "user",
                    "content": "Observation: Action Input JSON emas. Bitta obyekt yozing, qo'shtirnoq oddiy bo'lsin.",
                })
                continue

            observation = self.tools.execute(tool_name, params)
            if len(observation) > 3500:
                observation = observation[:3500] + "\n...(qisqartirildi)"
            messages.append({
                "role": "user",
                "content": "Observation (qadam " + str(step) + "):\n" + observation + "\n\nKod yozgan bo'lsang tekshir. Tugasa Final Answer.",
            })

        return "Qadamlar tugadi. So'rovni kichikroq qilib qayta bering."
