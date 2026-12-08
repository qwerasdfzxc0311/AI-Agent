from openai import OpenAI
import config

class LLM:
    def __init__(self, provider: str = None):
        self.provider = "ollama"
        self.client = OpenAI(api_key="ollama", base_url=config.OLLAMA_BASE_URL, timeout=90)
        self.model = config.OLLAMA_MODEL

    def chat(self, messages: list, temperature: float = None) -> str:
        temp = config.TEMPERATURE if temperature is None else temperature
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temp,
            )
            content = response.choices[0].message.content
            return content or ""
        except Exception as e:
            return (
                "[Xato] Ollama ishlamayapti yoki model topilmadi.\n"
                "1. ollama serve\n2. ollama list\n3. OLLAMA_MODEL=" + self.model + "\n"
                "Xato: " + str(e)
            )
