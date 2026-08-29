from fastapi import APIRouter
from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import Translation
from app.schemas.translation import (
    TranslationRequest,
    TranslationResponse,
)
from app.services.cache import (
    create_cache_key,
    redis_client,
)
from app.services.translation import translation_service


router = APIRouter(
    prefix="/api/v1/translate",
    tags=["Translation"],
)


@router.post(
    "/",
    response_model=TranslationResponse,
)
async def translate(
    request: TranslationRequest,
):

    cache_key = create_cache_key(
        request.source_language,
        request.target_language,
        request.text,
    )

    # --------------------------------------------------
    # 1. Redis
    # --------------------------------------------------

    cached = await redis_client.get(cache_key)

    if cached:
        return TranslationResponse.model_validate_json(
            cached
        )

    # --------------------------------------------------
    # 2. PostgreSQL
    # --------------------------------------------------

    async with AsyncSessionLocal() as session:

        result = await session.execute(
            select(Translation).where(
                Translation.source_language
                == request.source_language,

                Translation.target_language
                == request.target_language,

                Translation.source_text
                == request.text,
            )
        )

        existing = result.scalar_one_or_none()

        if existing:

            response = TranslationResponse(
                source_language=existing.source_language,
                target_language=existing.target_language,
                source_text=existing.source_text,
                translated_text=existing.translated_text,
                tone=existing.tone,
                emotion=existing.emotion,
                literal_meaning=existing.literal_meaning,
                intended_meaning=existing.intended_meaning,
                confidence=existing.confidence,
            )

            await redis_client.set(
                cache_key,
                response.model_dump_json(),
                ex=3600,
            )

            return response

    # --------------------------------------------------
    # 3. Gemini
    # --------------------------------------------------

    analysis = await translation_service.translate(
        request
    )

    response = TranslationResponse(
        source_language=request.source_language,
        target_language=request.target_language,
        source_text=request.text,
        translated_text=analysis.translated_text,
        tone=analysis.tone,
        emotion=analysis.emotion,
        literal_meaning=analysis.literal_meaning,
        intended_meaning=analysis.intended_meaning,
        confidence=analysis.confidence,
    )

    # --------------------------------------------------
    # 4. PostgreSQL
    # --------------------------------------------------

    async with AsyncSessionLocal() as session:

        translation = Translation(
            source_language=request.source_language,
            target_language=request.target_language,
            source_text=request.text,
            translated_text=analysis.translated_text,
            tone=analysis.tone,
            emotion=analysis.emotion,
            literal_meaning=analysis.literal_meaning,
            intended_meaning=analysis.intended_meaning,
            confidence=analysis.confidence,
        )

        session.add(translation)

        await session.commit()

    # --------------------------------------------------
    # 5. Redis
    # --------------------------------------------------

    await redis_client.set(
        cache_key,
        response.model_dump_json(),
        ex=3600,
    )

    return response
