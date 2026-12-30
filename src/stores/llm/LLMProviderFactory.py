from .LLMEnums import LLMProviders
from .providers import MistralProvider


class LLMProviderFactory:
    def __init__(self, config):
        self.config = config

    def create(self, provider: str | None):
        if provider is None:
            return None

        normalized_provider = provider.lower().strip()

        if normalized_provider == LLMProviders.MISTRAL.value:
            return MistralProvider(
                api_key=self.config.MISTRAL_API_KEY,
                default_input_max_characters=self.config.INPUT_DEFAULT_MAX_CHARACTERS,
                default_generation_max_output_tokens=self.config.GENERATION_DEFAULT_MAX_TOKENS,
                default_generation_temperature=self.config.GENERATION_DEFAULT_TEMPERATURE,
            )

        return None