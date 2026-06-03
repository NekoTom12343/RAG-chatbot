"""Ollama LLM handler."""
import requests
from config import OLLAMA_BASE_URL, LLM_MODEL, TEMPERATURE


class OllamaLLM:
    """Wrapper for Ollama LLM API."""

    def __init__(self, model: str = LLM_MODEL, base_url: str = OLLAMA_BASE_URL):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.generate_url = f"{self.base_url}/api/generate"
        self._verify_connection()

    def _verify_connection(self):
        """Verify Ollama is running and model is available."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code != 200:
                raise RuntimeError("Failed to connect to Ollama")
            print(f"[OK] Connected to Ollama at {self.base_url}")

            # Check if LLM model is available (be flexible with tags)
            tags = response.json().get("models", [])
            model_base_name = self.model.split(":")[0]  # Get base name (e.g., "qwen2.5" from "qwen2.5:7b")
            model_names = [m["name"].split(":")[0] for m in tags]
            if model_base_name not in model_names:
                print(f"[WARNING] {self.model} not found. Available models: {model_names}")
                print(f"Pull model with: ollama pull {self.model}")
        except Exception as e:
            print(f"[ERROR] Error connecting to Ollama: {e}")
            raise

    def generate(self, prompt: str, temperature: float = TEMPERATURE, stream: bool = False) -> str:
        """Generate text from prompt."""
        try:
            response = requests.post(
                self.generate_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "temperature": temperature,
                    "stream": stream,
                },
                timeout=300,
            )
            response.raise_for_status()

            if stream:
                result = ""
                for line in response.iter_lines():
                    if line:
                        result += line.decode() + "\n"
                return result
            else:
                return response.json()["response"]
        except Exception as e:
            print(f"Error generating response: {e}")
            raise

    def generate_answer(
        self, prompt: str, context: str, question: str, temperature: float = TEMPERATURE
    ) -> str:
        """Generate answer using RAG prompt template."""
        full_prompt = prompt.format(context=context, question=question)
        return self.generate(full_prompt, temperature=temperature)
