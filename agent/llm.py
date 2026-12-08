from openai import OpenAI
import config

class LLM:
    """Faqat local Ollama bilan ishlaydi"""

    def __init__(self, provider: str = None):
        self.provider = "ollama"
        self.client = OpenAI(
            api_key="ollama",
            base_url=config.OLLAMA_BASE_URL
        )
        self.model = config.OLLAMA_MODEL

    def chat(self, messages: list, temperature: float = None) -> str:
        temp = temperature if temperature is not None else config.TEMPERATURE
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temp,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"[Xato] Ollama ishlamayapti yoki model topilmadi.\n\nTekshiring:\n1. `ollama serve` ishga tushganmi?\n2. Model yuklanganmi? (`ollama list`)\n3. Model nomi to‘g‘rimi? (hozir: {self.model})\n\nXato: {str(e)}"
