from sqlalchemy import CheckConstraint, Index, Integer, String, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Bicycle(Base):
    __tablename__ = "bicycles"

    __table_args__ = (
        CheckConstraint(
            "available_count >= 0",
            name="ck_bicycles_available_count_nonnegative",
        ),
        Index(
            "ix_bicycles_brand_model",
            "brand",
            "model",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    brand: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    price_per_day: Mapped[int] = mapped_column(Integer, nullable=False)
    available_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    settings: Mapped[dict] = mapped_column(
        JSON().with_variant(JSONB, "postgresql"),
        nullable=False,
        server_default="{}",
    )

    rentals: Mapped[list["Rental"]] = relationship(
        back_populates="bicycle",
        lazy="raise",
    )

    @property
    def is_available(self) -> bool:
        return self.available_count > 0