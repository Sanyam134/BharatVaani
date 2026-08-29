from abc import ABC, abstractmethod

from google import genai
from google.genai import types

from app.config.settings import settings
from app.schemas.translation import (
    TranslationAnalysis,
    TranslationRequest,
)


class TranslationProvider(ABC):

    @abstractmethod
    async def translate(
        self,
        request: TranslationRequest,
    ) -> TranslationAnalysis:
        pass


class GeminiTranslationProvider(TranslationProvider):

    def __init__(self):

        if not settings.gemini_api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not configured"
            )

        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )

        self.model = settings.gemini_model

    async def translate(
        self,
        request: TranslationRequest,
    ) -> TranslationAnalysis:

        prompt = f"""
You are a professional multilingual translation
and communication-analysis engine.

Translate and analyze the following message.

SOURCE LANGUAGE:
{request.source_language}

TARGET LANGUAGE:
{request.target_language}

TEXT:
{request.text}

Perform the following tasks:

1. Translate the text naturally into the target language.

2. Identify the apparent tone of the speaker.

3. Identify the apparent emotion.

4. Explain the literal meaning.

5. Explain the likely intended meaning.

IMPORTANT:

- Preserve the original meaning.
- Do not invent context that is not supported by the text.
- Do not automatically classify criticism as sarcasm.
- Sarcasm should only be identified when there are linguistic
  or contextual indicators supporting it.
- Distinguish sarcasm from irony, humor, anger, frustration,
  and genuine praise.
- If the intent cannot reliably be determined, use "unknown"
  and provide a lower confidence score.
- Preserve names, numbers, dates, URLs and technical terms.
- Do not summarize the source text instead of translating it.
- The translation must remain faithful to the source.
"""

        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=TranslationAnalysis,
                max_output_tokens=2000,
            ),
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response"
            )

        try:
            return TranslationAnalysis.model_validate_json(
                response.text
            )

        except Exception as exc:
            raise RuntimeError(
                "Gemini returned an invalid structured response"
            ) from exc


def get_translation_provider() -> TranslationProvider:

    if settings.translation_provider == "gemini":
        return GeminiTranslationProvider()

    raise RuntimeError(
        f"Unsupported translation provider: "
        f"{settings.translation_provider}"
    )


translation_provider = get_translation_provider()


class TranslationService:

    async def translate(
        self,
        request: TranslationRequest,
    ) -> TranslationAnalysis:

        return await translation_provider.translate(request)


translation_service = TranslationService()
