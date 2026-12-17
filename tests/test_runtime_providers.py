import os, unittest
from unittest.mock import patch
from agent.runtime.providers import ModelConfig

class ProviderConfigTests(unittest.TestCase):
    def test_ollama_defaults(self):
        with patch.dict(os.environ, {}, clear=True):
            config = ModelConfig.from_env()
        self.assertEqual(config.provider, "ollama")
        self.assertEqual(config.model, "llama3.2")
        self.assertEqual(config.api_key, "ollama")

    def test_external_provider_requires_credentials(self):
        with patch.dict(os.environ, {"LLM_PROVIDER": "openai"}, clear=True):
            with self.assertRaises(ValueError):
                ModelConfig.from_env()

    def test_external_provider_config(self):
        env = {"LLM_PROVIDER": "custom", "LLM_BASE_URL": "https://example.invalid/v1",
               "LLM_MODEL": "model-x", "LLM_API_KEY": "secret"}
        with patch.dict(os.environ, env, clear=True):
            config = ModelConfig.from_env()
        self.assertEqual(config.model, "model-x")
        self.assertEqual(config.provider, "custom")

if __name__ == "__main__":
    unittest.main()
