import os
from dotenv import load_dotenv

load_dotenv()

DEFAULT_PROVIDER = "ollama"

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

MAX_STEPS = int(os.getenv("MAX_STEPS", "18"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.35"))
MEMORY_FILE = os.getenv("MEMORY_FILE", "memory.json")
KNOWLEDGE_DIR = os.getenv("KNOWLEDGE_DIR", "knowledge")
