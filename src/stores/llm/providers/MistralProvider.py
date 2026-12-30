import logging

from mistralai.client import Mistral

from ..LLMEnums import MistralEnums
from ..LLMInterface import LLMInterface


class MistralProvider(LLMInterface):

    def __init__(
        self,
        api_key: str,
        api_url: str | None = None,
        default_input_max_characters: int = 1024,
        default_generation_max_output_tokens: int = 200,
        default_generation_temperature: float = 0.1,
        client=None,
    ):
        self.api_key = api_key
        self.api_url = api_url

        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None

        if client is not None:
            self.client = client
        elif api_url:
            self.client = Mistral(api_key=api_key, server_url=api_url)
        else:
            self.client = Mistral(api_key=api_key)

        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def process_text(self, text: str) -> str:
        return text[: self.default_input_max_characters].strip()

    def construct_prompt(self, prompt: str, role: str) -> dict:
        return {
            "role": role,
            "content": self.process_text(prompt),
        }

    async def generate_text(
        self,
        prompt: str,
        chat_history: list[dict] | None = None,
        max_output_tokens: int = None,
        temperature: float = None,
    ) -> str | None:
        if not self.client:
            self.logger.error("Mistral client was not set")
            return None

        if not self.generation_model_id:
            self.logger.error("Generation model for Mistral was not set")
            return None

        if chat_history is None:
            messages = []
        else:
            messages = list(chat_history)

        messages.append(self.construct_prompt(prompt=prompt, role=MistralEnums.USER.value))

        max_output_tokens = (
            max_output_tokens
            if max_output_tokens is not None
            else self.default_generation_max_output_tokens
        )
        temperature = (
            temperature
            if temperature is not None
            else self.default_generation_temperature
        )

        try:
            response = await self.client.chat.complete_async(
                model=self.generation_model_id,
                messages=messages,
                max_tokens=max_output_tokens,
                temperature=temperature,
            )
        except Exception:
            self.logger.exception("Error while generating text with Mistral")
            return None

        if not response or not getattr(response, "choices", None):
            self.logger.error("Error while generating text with Mistral")
            return None

        first_choice = response.choices[0]
        message = getattr(first_choice, "message", None)
        content = getattr(message, "content", None) if message else None
        if not content:
            self.logger.error("Error while generating text with Mistral")
            return None

        return content

    async def embed_text(self, text: str, document_type: str = None) -> list[float] | None:
        if not self.client:
            self.logger.error("Mistral client was not set")
            return None

        if not self.embedding_model_id:
            self.logger.error("Embedding model for Mistral was not set")
            return None

        try:
            response = await self.client.embeddings.create_async(
                model=self.embedding_model_id,
                inputs=[self.process_text(text)],
            )
        except Exception:
            self.logger.exception("Error while embedding text with Mistral")
            return None

        if not response or not getattr(response, "data", None):
            self.logger.error("Error while embedding text with Mistral")
            return None

        first_item = response.data[0]
        embedding = getattr(first_item, "embedding", None)
        if not embedding:
            self.logger.error("Error while embedding text with Mistral")
            return None

        return embedding