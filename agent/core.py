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

        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Kontekst:\n{self.memory.get_context()}\n\nFoydalanuvchi: {user_input}"}
        ]

        for step in range(self.max_steps):
            response = self.llm.chat(messages)
            messages.append({"role": "assistant", "content": response})

            # Final Answer bormi?
            if "Final Answer:" in response:
                answer = response.split("Final Answer:")[-1].strip()
                self.memory.add_conversation("assistant", answer)
                return answer

            # Action bormi?
            action_match = re.search(r"Action:\s*(\w+)", response)
            input_match = re.search(r"Action Input:\s*(\{.*?\})", response, re.DOTALL)

            if action_match and input_match:
                tool_name = action_match.group(1).strip()
                try:
                    params = json.loads(input_match.group(1))
                except:
                    params = {}

                observation = self.tools.execute(tool_name, params)
                messages.append({"role": "user", "content": f"Observation: {observation}"})
            else:
                # Agar format bo‘lmasa, to‘g‘ridan-to‘g‘ri javob deb hisoblaymiz
                self.memory.add_conversation("assistant", response)
                return response

        return "Maksimal qadamlar soniga yetdim. Iltimos, so‘rovni soddalashtiring."
