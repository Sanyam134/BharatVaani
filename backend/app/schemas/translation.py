from typing import Literal

from pydantic import BaseModel, Field


class TranslationRequest(BaseModel):
    source_language: str = Field(
        ...,
        min_length=2,
        max_length=10,
    )

    target_language: str = Field(
        ...,
        min_length=2,
        max_length=10,
    )

    text: str = Field(
        ...,
        min_length=1,
        max_length=5000,
    )


class TranslationAnalysis(BaseModel):
    translated_text: str = Field(
        description="Natural translation of the source text."
    )

    tone: Literal[
        "neutral",
        "friendly",
        "formal",
        "informal",
        "sarcastic",
        "ironic",
        "angry",
        "frustrated",
        "humorous",
        "respectful",
        "rude",
        "threatening",
        "apologetic",
        "sad",
        "excited",
        "unknown",
    ] = Field(
        description="The apparent tone of the speaker."
    )

    emotion: Literal[
        "neutral",
        "joy",
        "sadness",
        "anger",
        "fear",
        "surprise",
        "disgust",
        "frustration",
        "amusement",
        "excitement",
        "unknown",
    ] = Field(
        description="The apparent emotional state expressed by the text."
    )

    literal_meaning: str = Field(
        description=(
            "The literal meaning of the text without "
            "interpreting sarcasm or hidden intent."
        )
    )

    intended_meaning: str = Field(
        description=(
            "The likely intended meaning in context, "
            "including sarcasm, irony, teasing, or indirect meaning "
            "when supported by the text."
        )
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description=(
            "Confidence in the tone and intended-meaning analysis, "
            "between 0 and 1."
        )
    )


class TranslationResponse(BaseModel):
    source_language: str
    target_language: str
    source_text: str

    translated_text: str

    tone: str
    emotion: str

    literal_meaning: str
    intended_meaning: str

    confidence: float
