from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/languages", tags=["Languages"])

LANGUAGES = [
    {"code": "en", "name": "English"},
    {"code": "hi", "name": "Hindi"},
    {"code": "bn", "name": "Bengali"},
    {"code": "gu", "name": "Gujarati"},
    {"code": "mr", "name": "Marathi"},
    {"code": "ta", "name": "Tamil"},
    {"code": "te", "name": "Telugu"},
    {"code": "kn", "name": "Kannada"},
    {"code": "ml", "name": "Malayalam"},
    {"code": "pa", "name": "Punjabi"},
    {"code": "or", "name": "Odia"},
    {"code": "as", "name": "Assamese"},
    {"code": "ur", "name": "Urdu"},
    {"code": "sa", "name": "Sanskrit"},
]


@router.get("/")
async def get_languages():
    return {
        "languages": LANGUAGES
    }
