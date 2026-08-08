from dataclasses import dataclass
from decouple import config


@dataclass(frozen=True)
class AISettings:
    groq_api_key: str = config('GROQ_API_KEY', default='')
    groq_model: str = config('GROQ_MODEL', default='llama-3.1-70b-versatile')
    hf_api_token: str = config('HF_API_TOKEN', default='')
    hf_embedding_model: str = config('HF_EMBEDDING_MODEL', default='sentence-transformers/all-MiniLM-L6-v2')
    hf_zero_shot_model: str = config('HF_ZERO_SHOT_MODEL', default='facebook/bart-large-mnli')
    request_timeout: int = config('AI_REQUEST_TIMEOUT', default=60, cast=int)


settings = AISettings()
