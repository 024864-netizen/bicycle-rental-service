
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Rental(Base):
    __tablename__ = "rentals"

    __table_args__ = (
        Index(
            "ix_rentals_customer_start_date",
            "customer_id",
            "start_date",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    bicycle_id: Mapped[int] = mapped_column(
        ForeignKey("bicycles.id", name="fk_rentals_bicycle_id"),
        nullable=False,
    )

    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id", name="fk_rentals_customer_id"),
        nullable=False,
    )

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    start_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    end_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    bicycle: Mapped["Bicycle"] = relationship(
        back_populates="rentals",
        lazy="raise",
    )

    customer: Mapped["Customer"] = relationship(
        back_populates="rentals",
        lazy="raise",
    )

    user: Mapped["User | None"] = relationship(
        back_populates="rentals",
        lazy="raise",
    )
