import re
import json
from .llm import LLM
from .memory import Memory
from .tools import ToolRegistry
from .prompts import SYSTEM_PROMPT
import config

class UniversalAgent:
    def __init__(self, provider: str = None):
        self.llm = LLM(provider)
        self.memory = Memory()
        self.tools = ToolRegistry()
        self.max_steps = config.MAX_STEPS

    def run(self, user_input: str) -> str:
        self.memory.add_conversation("user", user_input)

        tools_desc = self.tools.get_tools_description()
        system = SYSTEM_PROMPT.format(tools_description=tools_desc)
        context = self.memory.get_context(limit=10)

        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Kontekst:\n{context}\n\nFoydalanuvchi so‘rovi: {user_input}"}
        ]

        for step in range(self.max_steps):
            response = self.llm.chat(messages)

            if isinstance(response, str) and response.startswith("[Xato]"):
                return response

            messages.append({"role": "assistant", "content": response})

            if "Final Answer:" in response:
                answer = response.split("Final Answer:")[-1].strip()
                self.memory.add_conversation("assistant", answer)
                return answer

            action_match = re.search(r"Action:\s*([\w_]+)", response, re.IGNORECASE)
            input_match = re.search(r"Action Input:\s*(\{.*?")\s*(?=\n|Action|Thought|Final|$)", response, re.DOTALL)

            if not input_match:
                input_match = re.search(r"Action Input:\s*(\{.*?\})", response, re.DOTALL)

            if action_match:
                tool_name = action_match.group(1).strip()
                params = {}
                if input_match:
                    raw = input_match.group(1).strip()
                    try:
                        params = json.loads(raw)
                    except json.JSONDecodeError:
                        params = {"input": raw}

                observation = self.tools.execute(tool_name, params)
                messages.append({
                    "role": "user",
                    "content": f"Observation:\n{observation}\n\nAgar vazifa tugagan bo‘lsa Final Answer ber. Aks holda davom et."
                })
            else:
                self.memory.add_conversation("assistant", response)
                return response

        return "Maksimal qadamlar soniga yetdim. So‘rovni kichikroq qismlarga bo‘lib bering."
