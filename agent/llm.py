from openai import OpenAI
import config

class LLM:
    def __init__(self, provider: str = None):
        self.provider = (provider or config.DEFAULT_PROVIDER).lower()
        self.client = None
        self.model = None
        self._setup()

    def _setup(self):
        if self.provider == "openai":
            self.client = OpenAI(api_key=config.OPENAI_API_KEY, base_url=config.OPENAI_BASE_URL)
            self.model = config.OPENAI_MODEL
        elif self.provider == "groq":
            self.client = OpenAI(api_key=config.GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
            self.model = config.GROQ_MODEL
        elif self.provider == "xai":
            self.client = OpenAI(api_key=config.XAI_API_KEY, base_url="https://api.x.ai/v1")
            self.model = config.XAI_MODEL
        elif self.provider == "ollama":
            self.client = OpenAI(api_key="ollama", base_url=config.OLLAMA_BASE_URL)
            self.model = config.OLLAMA_MODEL
        else:
            raise ValueError(f"Noma’lum provider: {self.provider}")

    def chat(self, messages: list, temperature: float = None) -> str:
        temp = temperature if temperature is not None else config.TEMPERATURE
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temp,
        )
        return response.choices[0].message.content
