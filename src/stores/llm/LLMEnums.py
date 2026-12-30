from enum import Enum


class LLMProviders(Enum):
    MISTRAL = "mistral"


class MistralEnums(Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


class DocumentTypeEnum(Enum):
    DOCUMENT = "document"
    QUERY = "query"