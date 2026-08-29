from sqlalchemy import Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class Translation(Base):

    __tablename__ = "translations"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    source_language: Mapped[str] = mapped_column(
        String(10),
        index=True,
    )

    target_language: Mapped[str] = mapped_column(
        String(10),
        index=True,
    )

    source_text: Mapped[str] = mapped_column(
        Text
    )

    translated_text: Mapped[str] = mapped_column(
        Text
    )

    tone: Mapped[str] = mapped_column(
        String(30),
        default="unknown",
    )

    emotion: Mapped[str] = mapped_column(
        String(30),
        default="unknown",
    )

    literal_meaning: Mapped[str] = mapped_column(
        Text,
        default="",
    )

    intended_meaning: Mapped[str] = mapped_column(
        Text,
        default="",
    )

    confidence: Mapped[float] = mapped_column(
        Float,
        default=0.0,
    )
